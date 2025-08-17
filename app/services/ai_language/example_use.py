import os
import json
from typing import List, Dict
from ai_language import AzureTextAnalytics  # your class file

current_dir = os.path.dirname(__file__)
file_path = os.path.join(current_dir, "mock_data.json")


def extract_text_from_read_results(data: dict) -> str:
    """Concatenate all lines from all pages in readResults."""
    lines = []
    for page in data.get("analyzeResult", {}).get("readResults", []):
        for line in page.get("lines", []):
            lines.append(line.get("text", ""))
    return "\n".join(lines)


def extract_book_details(data: dict) -> Dict[str, str]:
    """Extract key fields like Title, Author, Summary from documentResults."""
    details = {}
    for doc in data.get("analyzeResult", {}).get("documentResults", []):
        if doc.get("docType") == "form-BookDetails":
            fields = doc.get("fields", {})
            details["Title"] = fields.get("Title", {}).get("valueString", "")
            details["Author"] = fields.get("Author", {}).get("valueString", "")
            details["Publisher"] = fields.get(
                "Publisher", {}).get(
                "valueString", "")
            details["PublicationYear"] = str(
                fields.get(
                    "PublicationYear", {}).get(
                    "valueInteger", ""))
            details["ISBN"] = fields.get("ISBN", {}).get("valueString", "")
            details["Summary"] = fields.get(
                "Summary", {}).get(
                "valueString", "")
    return details


def extract_chapters(data: dict) -> List[Dict[str, str]]:
    """Extract chapters with titles and page numbers from documentResults."""
    chapters = []
    for doc in data.get("analyzeResult", {}).get("documentResults", []):
        if doc.get("docType") == "form-TableOfContents":
            for chapter in doc.get(
                "fields",
                {}).get(
                "Chapters",
                {}).get(
                "valueArray",
                    []):
                chapter_title = chapter.get(
                    "ChapterTitle", {}).get(
                    "valueString", "")
                page_number = chapter.get(
                    "PageNumber", {}).get(
                    "valueInteger", "")
                if chapter_title and page_number:
                    chapters.append(
                        {"title": chapter_title, "page": page_number})
    return chapters


def main():
    analytics = AzureTextAnalytics()  # Initialize the class once

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    full_text = extract_text_from_read_results(data)
    print("=== Extracted Text (first 1000 chars) ===")
    print(full_text[:1000])

    details = extract_book_details(data)
    print("\n=== Book Details ===")
    for k, v in details.items():
        print(f"{k}: {v}")

    chapters = extract_chapters(data)
    print("\n=== Chapters ===")
    for ch in chapters:
        print(f"Page {ch['page']}: {ch['title']}")

    if full_text.strip():
        print("\n=== Key Phrases from Extracted Text ===")
        key_phrases = analytics.extract_key_phrases(full_text)
        for i, phrase in enumerate(key_phrases, 1):
            print(f"{i}. {phrase}")

        print("\n=== Recognized Entities from Extracted Text ===")
        entities = analytics.recognize_entities(full_text)
        for ent in entities:
            print(
                f"{ent['text']} (Category: {ent['category']}, Confidence: {ent['confidence_score']:.2f})")


if __name__ == "__main__":
    main()
