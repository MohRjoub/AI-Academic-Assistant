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

from app.utils.pptx_processor import PPTXProcessor

load_dotenv()


def extract_formulas_from_azure_result(azure_result: dict) -> list:
    """
    Extract formulas from the 'formulas' field in Azure DI result.
    """
    formulas = []
    for formula in azure_result.get("formulas", []):
        content = formula.get("content", "").strip()
        if content:
            formulas.append(content)
    print("[DEBUG] Extracted formulas:", formulas)
    return formulas


class DocumentAnalyzer:
    """Analyze PDF or PPTX documents using Azure Document Intelligence."""

    def __init__(self):
        load_dotenv()
        form_recognizer_key = os.getenv("AZURE_DOCUMENT_KEY")
        endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        print(form_recognizer_key, endpoint)
        if not form_recognizer_key or not endpoint:
            raise ValueError(
                "Missing FORMRECOGNIZER_KEY or AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT in .env"
            )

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
                    DocumentAnalysisFeature.FORMULAS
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
                azure_dict = result.as_dict()
                styled_text = self.extract_text_with_styles(file_path)
                formulas = extract_formulas_from_azure_result(azure_dict)

                output_json = {
                    "azure_result": azure_dict,
                    "styled_text": styled_text,
                    "formulas": formulas
                }

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(output_json, f, indent=2, ensure_ascii=False)

                return output_json

            elif ext == ".pptx":
                styled_text = self.extract_text_from_pptx(file_path)
                if styled_text.startswith("⚠️"):
                    return {"error": styled_text}

                output_json = {
                    "azure_result": {},
                    "styled_text": styled_text,
                    "formulas": []  # PPTX formulas treated as plain text
                }

                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(output_json, f, indent=2, ensure_ascii=False)

                return output_json

            return "Unsupported file type. Please upload PDF or PPTX."

        except (AzureError, OSError) as exc:
            return f"Error analyzing document: {exc}"


def process_uploaded_file(file_path: str) -> dict:
    """
    Unified handler for uploaded files. For pptx: convert to PDF, extract figures. For PDF: extract images.
    Returns dict with keys: 'pdf_path', 'figures', 'file_type', 'json_path', 'json_data'.
    """
    ext = os.path.splitext(file_path)[-1].lower()
    result = {"file_type": ext}
    analyzer = DocumentAnalyzer()
    pptx_proc = PPTXProcessor()

    if ext == ".pptx":
        pdf_path = pptx_proc.convert_to_pdf_min_pages(file_path)
        figures = pptx_proc.extract_and_store_figures(file_path)
        result["pdf_path"] = pdf_path
        result["figures"] = figures
        print(
            "[process_uploaded_file] Analyzing converted PDF with Azure DI...", flush=True)
        json_data = analyzer.analyze_document(pdf_path)

    elif ext == ".pdf":
        pdf_path = file_path
        figures = pptx_proc.extract_images(file_path)
        result["pdf_path"] = pdf_path
        result["figures"] = figures
        json_data = analyzer.analyze_document(pdf_path)
    else:
        raise ValueError(
            "Unsupported file type. Only PDF and PPTX are supported.")
    result["json_data"] = json_data
    result["json_path"] = None
    if "error" not in json_data:
        outputs = [f for f in os.listdir("outputs") if f.startswith(
            "result_") and f.endswith(".json")]
        outputs.sort(key=lambda x: os.path.getmtime(
            os.path.join("outputs", x)), reverse=True)
        if outputs:
            result["json_path"] = os.path.join("outputs", outputs[0])

    result["formulas"] = json_data.get("formulas", [])

    return result
