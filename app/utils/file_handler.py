import os
import uuid
import json
import fitz
from dotenv import load_dotenv
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError
from azure.ai.documentintelligence.models import DocumentAnalysisFeature

try:
    from pptx import Presentation
except ImportError:
    Presentation = None

from app.services.key_vault_service import KeyVaultService
from app.services.Summarization.summary_service import SummaryService
from app.utils.pptx_processor import PPTXProcessor
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient


def build_summary_service(vault_url: str | None = None) -> SummaryService:
    """Build summary service from Key Vault secrets."""
    kv = KeyVaultService(vault_url)
    endpoint = kv.get_secret("AzureLanguageEndpoint")
    key = kv.get_secret("AzureLanguageKey")
    return SummaryService(endpoint, key)


class DocumentAnalyzer:
    """Analyze PDF or PPTX documents using Azure Document Intelligence."""

    def __init__(self):
        load_dotenv()

        vault_url = os.getenv("VAULT_URL")
        if not vault_url:
            raise ValueError("Missing VAULT_URL in .env file")

        credential = DefaultAzureCredential()
        secret_client = SecretClient(vault_url=vault_url, credential=credential)

        form_recognizer_key = secret_client.get_secret("FORMRECOGNIZERKEY").value
        endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        if not endpoint:
            raise ValueError("Missing AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT in .env file")

        self.client = DocumentIntelligenceClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(form_recognizer_key)
        )

    @staticmethod
    def extract_text_with_styles(pdf_path: str) -> str:
        """Extract text with font styles from a PDF file."""
        doc = fitz.open(pdf_path)
        styled_text = ""
        for page_num, page in enumerate(doc, start=1):
            styled_text += f"\n--- Page {page_num} ---\n"
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        font = span.get("font", "").lower()
                        text = span.get("text", "")
                        if "bold" in font:
                            text = f"**{text}**"
                        if "italic" in font or "oblique" in font:
                            text = f"_{text}_"
                        styled_text += text
                    styled_text += "\n"
        return styled_text.strip()

    @staticmethod
    def extract_text_from_pptx(pptx_path: str) -> str:
        """Extract text from PPTX slides."""
        if Presentation is None:
            return "⚠️ python-pptx not installed."
        prs = Presentation(pptx_path)
        text_out = ""
        for i, slide in enumerate(prs.slides, start=1):
            text_out += f"\n--- Slide {i} ---\n"
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text_out += shape.text + "\n"
        return text_out.strip()

    def analyze_document(self, file_path: str) -> str:
        """Analyze a document and return extracted content."""
        if not file_path:
            return "Please provide a PDF or PPTX file."
        ext = os.path.splitext(file_path)[-1].lower()
        os.makedirs("outputs", exist_ok=True)
        uid = uuid.uuid4().hex[:8]
        json_path = os.path.join("outputs", f"result_{uid}.json")

        try:
            if ext == ".pdf":
                features = [
                    DocumentAnalysisFeature.STYLE_FONT,
                ]
                with open(file_path, "rb") as f:
                    file_bytes = f.read()

                poller = self.client.begin_analyze_document(
                    model_id="prebuilt-layout",
                    body=file_bytes,
                    content_type="application/pdf",
                    features=features,
                )
                result = poller.result()

                styled_text = self.extract_text_with_styles(file_path)

                output_json = {
                    "azure_result": result.as_dict(),
                    "styled_text": styled_text
                }

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(output_json, f, indent=2, ensure_ascii=False)

                return (
                    f"Analysis complete.\nJSON saved to {json_path}"
                )

            if ext == ".pptx":
                styled_text = self.extract_text_from_pptx(file_path)
                if styled_text.startswith("⚠️"):
                    return styled_text

                output_json = {
                    "azure_result": {},
                    "styled_text": styled_text
                }

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(output_json, f, indent=2, ensure_ascii=False)

                return (
                    "Analysis complete (PPTX only: text extracted).\n"
                    f"JSON saved to {json_path}"
                )

            return "Unsupported file type. Please upload PDF or PPTX."

        except (AzureError, OSError) as exc:
            return f"Error analyzing document: {exc}"


def extract_images_from_pdf(pdf_path: str, output_dir: str = "stored_figures") -> list:
    """Extract images from a PDF and save to output_dir. Returns list of image paths."""
    os.makedirs(output_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    image_paths = []
    for page_index in range(len(doc)):
        page = doc[page_index]
        images = page.get_images(full=True)
        for img_index, img in enumerate(images):
            xref = img[0]
            base = os.path.splitext(os.path.basename(pdf_path))[0]
            img_bytes = doc.extract_image(xref)
            ext = img_bytes["ext"]
            img_data = img_bytes["image"]
            img_filename = f"{base}_page{page_index+1}_img{img_index+1}.{ext}"
            img_path = os.path.join(output_dir, img_filename)
            with open(img_path, "wb") as f:
                f.write(img_data)
            image_paths.append(img_path)
    return image_paths


def process_uploaded_file(file_path: str) -> dict:
    """
    Unified handler for uploaded files. For pptx: convert to PDF, extract figures. For PDF: extract images.
    Returns dict with keys: 'pdf_path', 'figures', 'file_type', 'json_path', 'json_data'.
    """
    ext = os.path.splitext(file_path)[-1].lower()
    result = {"file_type": ext}
    analyzer = DocumentAnalyzer()

    if ext == ".pptx":
        pptx_proc = PPTXProcessor()
        pdf_path = pptx_proc.convert_to_pdf_min_pages(file_path)
        figures = pptx_proc.extract_and_store_figures(file_path)
        result["pdf_path"] = pdf_path
        result["figures"] = figures
        print("[process_uploaded_file] Analyzing converted PDF with Azure DI...", flush=True)
        analyzer.analyze_document(pdf_path)

    elif ext == ".pdf":
        pdf_path = file_path
        figures = extract_images_from_pdf(file_path)
        result["pdf_path"] = pdf_path
        result["figures"] = figures
        print("[process_uploaded_file] Analyzing PDF with Azure DI...", flush=True)
        analyzer.analyze_document(pdf_path)

    else:
        raise ValueError("Unsupported file type. Only PDF and PPTX are supported.")

    outputs = [f for f in os.listdir("outputs") if f.startswith("result_") and f.endswith(".json")]
    outputs.sort(key=lambda x: os.path.getmtime(os.path.join("outputs", x)), reverse=True)

    if outputs:
        json_path = os.path.join("outputs", outputs[0])
        result["json_path"] = json_path
        with open(json_path, "r", encoding="utf-8") as f:
            result["json_data"] = json.load(f)
    else:
        result["json_path"] = None
        result["json_data"] = None

    return result
