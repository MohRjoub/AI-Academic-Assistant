import os
import uuid
import json
import fitz
import gradio as gr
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
        kv = KeyVaultService(vault_url)
        key = kv.get_secret("FORMRECOGNIZERKEY")
        endpoint = kv.get_secret("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        if not endpoint:
            raise ValueError(
                "Missing AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT in Key Vault"
            )
        self.client = DocumentIntelligenceClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key),
        )
        self.summary_service = build_summary_service(vault_url)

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
                    DocumentAnalysisFeature.FORMULAS,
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
                output_json = result.as_dict()
                output_json["styled_text"] = styled_text
                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(output_json, f, indent=2, ensure_ascii=False)
                formulas = []
                for page in getattr(result, "pages", []):
                    if hasattr(page, "formulas") and page.formulas:
                        formulas.extend(
                            [f.as_dict() for f in page.formulas]
                        )
                if not formulas:
                    return (
                        f"Analysis complete.\nJSON saved to {json_path}\n"
                        "Formulas found: 0"
                    )
                return (
                    f"Analysis complete.\nJSON saved to {json_path}\n"
                    f"Formulas found: {len(formulas)}"
                )
            if ext == ".pptx":
                styled_text = self.extract_text_from_pptx(file_path)
                if styled_text.startswith("⚠️"):
                    return styled_text
                output_json = {"styled_text": styled_text, "formulas": []}
                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(output_json, f, indent=2, ensure_ascii=False)
                return (
                    "Analysis complete (PPTX only: text extracted).\n"
                    f"JSON saved to {json_path}"
                )
            return "Unsupported file type. Please upload PDF or PPTX."
        except (AzureError, OSError) as exc:
            return f"Error analyzing document: {exc}"
