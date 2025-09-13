"""
topics_extraction.py

Extracts topics and subtopics from styled JSON paragraph data.
"""
import json
from typing import Optional, Dict, Any, List
from .text_cleaner import FilteringAndCleaning
from .figures_processor import process_document as process_figures


def extract_topics(data: str) -> Dict[str, Any]:
    """
    Extract topics from a structured JSON file.

    Args:
        file_path (str): Path to the JSON file.

    Returns:
        dict: A dictionary containing topics.
    """
    paragraphs = data["paragraphs"]
    figures = data.get("figures", [])
    formulas = data.get("formulas", [])
    topics_structure: List[dict] = []
    current_topic: Optional[dict] = None
    last_block = None

    for block in paragraphs:
        role = block.get("role", "")
        content = block.get("content", "").strip()

        if role == "sectionHeading":
            if current_topic and content == current_topic.get("content", ""):
                continue

            if content.lower().strip() == "references":
                if current_topic:
                    topics_structure.append(current_topic)
                    if last_block:
                        current_topic["end"] = last_block.get("spans", [{}])[-1].get("offset", 0) + \
                            last_block.get("spans", [{}])[-1].get("length", 0)
                current_topic = None
                continue

            if current_topic:
                topics_structure.append(current_topic)
                if last_block:
                    current_topic["end"] = last_block.get("spans", [{}])[-1].get("offset", 0) + \
                        last_block.get("spans", [{}])[-1].get("length", 0)

            current_topic = {
                "content": content,
                "paragraph": "",
                "start": block.get("spans", [{}])[0].get("offset", 0)
            }

        elif role == "paragraph" and isinstance(current_topic, dict):
            current_topic["paragraph"] = f"{current_topic.get('paragraph', '')}\n{content}".strip(
            )
            current_topic.setdefault("formulas", []).extend(formulas)
            current_topic.setdefault("figures", []).extend(figures)
        last_block = block

    if current_topic:
        topics_structure.append(current_topic)
        if last_block:
            current_topic["end"] = last_block.get("spans", [
                                                  {}])[-1].get("offset", 0) + \
                                                last_block.get("spans", [{}])[-1].get("length", 0)

    topics = {"topics": topics_structure,
              "figures": figures, "formulas": formulas}
    topics = process_figures(topics)
    cleaner = FilteringAndCleaning({"azure_result": {}})
    topics = cleaner.clean_topics(topics)
    with open("cleaned_topics.json", "w", encoding="utf-8") as f:
        json.dump(topics, f, indent=2, ensure_ascii=False)

    return topics
