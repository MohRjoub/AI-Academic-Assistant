"""
Module for analyzing PDF documents using Azure Document Intelligence
and PyMuPDF, with styled text extraction. Uses Azure Key Vault for secret management.
"""

import os
import uuid
import json
import fitz
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest, DocumentAnalysisFeature


class DocumentAnalyzer:
    """
    Class for analyzing PDF documents with styled text extraction
    and Azure Document Intelligence.
    """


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
    def extract_text_with_styles(pdf_path):
        """Extract text from a PDF file with font styles (bold/italic) using PyMuPDF."""
        doc = fitz.open(pdf_path)
        styled_text = ""
        for page_num, page in enumerate(doc, start=1):
            styled_text += f"\n--- Page {page_num} (Styled) ---\n"
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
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

    def analyze_document(self, file_path=None, file_url=None, pages="all"):
        """Analyze a PDF using Azure Document Intelligence and extract styled text."""
        if not file_path and not file_url:
            return "Please upload a PDF file or provide a URL."

        os.makedirs("outputs", exist_ok=True)
        uid = uuid.uuid4().hex[:8]
        json_path = os.path.join("outputs", f"result_{uid}.json")

        try:
            features = [DocumentAnalysisFeature.STYLE_FONT]

            if file_url:
                request = AnalyzeDocumentRequest(url_source=file_url)
                poller = self.client.begin_analyze_document(
                    model_id="prebuilt-layout",
                    analyze_request=request,
                    features=features
                )
            else:
                with open(file_path, "rb") as f:
                    file_bytes = f.read()
                poller = self.client.begin_analyze_document(
                    model_id="prebuilt-layout",
                    body=file_bytes,
                    content_type="application/pdf",
                    pages=None if pages == "all" else pages,
                    features=features
                )

            result = poller.result()
            styled_text = self.extract_text_with_styles(file_path) if file_path else ""

            with open(json_path, "w", encoding="utf-8") as f:
                json.dump({
                    "azure_result": result.as_dict(),
                    "styled_text": styled_text
                }, f, indent=2, ensure_ascii=False)

            return f"Analysis complete. JSON saved to {json_path}"

        except (AzureError, OSError) as e:
            return f"Error analyzing document: {e}"
