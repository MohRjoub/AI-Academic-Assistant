import os
import json
from dotenv import load_dotenv
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

load_dotenv()

AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT")
AZURE_KEY = os.getenv("AZURE_KEY")


class AzureTextSummarizer:
    def __init__(self):
        endpoint = AZURE_ENDPOINT
        key = AZURE_KEY

        if not endpoint or not key:
            raise ValueError("Azure endpoint and key must be provided via env variables.")

        self.client = TextAnalyticsClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key)
        )

    def _normalize_to_documents(self, data):
        documents = []

        if isinstance(data, dict) and "documents" in data:
            for doc in data["documents"]:
                documents.append({
                    "id": str(doc.get("id", len(documents) + 1)),
                    "language": doc.get("language", "en"),
                    "text": doc.get("text", "").strip()
                })
            return documents

        if "analyzeResult" in data:
            page_texts = []
            for page in data.get("analyzeResult", {}).get("readResults", []):
                lines = [line.get("text", "") for line in page.get("lines", [])]
                page_texts.append(" ".join(lines).strip())

            chapters = data.get("analyzeResult", {}).get("documentResults", [])
            chapter_list = [
                (ch.get("ChapterTitle", {}).get("valueString", ""), ch.get("PageNumber", {}).get("valueInteger", 1))
                for toc in chapters
                for ch in toc.get("fields", {}).get("Chapters", {}).get("valueArray", [])
            ]
            chapter_list.sort(key=lambda x: x[1])

            if chapter_list:
                for i, (title, start_page) in enumerate(chapter_list):
                    start_idx = start_page - 1
                    end_idx = chapter_list[i + 1][1] - 1 if i + 1 < len(chapter_list) else len(page_texts)
                    text_content = " ".join(page_texts[start_idx:end_idx]).strip()
                    if text_content:
                        documents.append({
                            "id": str(i + 1),
                            "language": "en",
                            "text": text_content
                        })
            else:
                all_text = " ".join(page_texts).strip()
                documents.append({
                    "id": "1",
                    "language": "en",
                    "text": all_text
                })
            return documents

        if isinstance(data, str):
            documents.append({"id": "1", "language": "en", "text": data.strip()})
            return documents

        if isinstance(data, list) and all(isinstance(x, str) for x in data):
            for i, txt in enumerate(data):
                documents.append({"id": str(i + 1), "language": "en", "text": txt.strip()})
            return documents

        raise ValueError("Unsupported JSON structure for normalization.")

    def summarize_from_file(self, file_path: str):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        documents = self._normalize_to_documents(data)

        poller = self.client.begin_abstract_summary(documents)
        results = list(poller.result())

        output = {
            "documents": [],
            "errors": [],
            "modelVersion": "2025-08-13-preview"
        }

        for doc in results:
            summaries = []
            if hasattr(doc, "summaries"):
                summaries = [s.text for s in doc.summaries]
            output["documents"].append({
                "id": getattr(doc, "id", None),
                "summary": summaries
            })

        return output
