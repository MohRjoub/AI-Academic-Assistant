"""
topics_extraction.py

Extracts topics and subtopics from styled JSON paragraph data.
"""

from typing import Optional, Dict, Any, List
from .text_cleaner import FilteringAndCleaning
from .figures_processor import process_document as process_figures
from .formula_processor import process_document as process_formulas


def extract_topics(data: str) -> Dict[str, Any]:
    """
    Extract topics and subtopics from a structured JSON file.

    Args:
        file_path (str): Path to the JSON file.

    Returns:
        dict: A dictionary containing topics and their subtopics.
    """
    data = process_figures(process_formulas(data))
    data = data["paragraphs"]
    topics_structure: List[dict] = []
    current_topic: Optional[dict] = None

    for block in data:
        role = block.get("role", "")
        content = block.get("content", "").strip()
        formulas = block.get("formulas", [])
        figures = block.get("figures", [])

        if role == "sectionHeading":
            if current_topic and content not in current_topic.get("content", ""):
                topics_structure.append(current_topic)
            current_topic = {"content": content, "paragraph": "", "formulas": formulas,
                             "figures": figures}

        elif role == "paragraph" and isinstance(current_topic, dict):
            current_topic["paragraph"] = f"{current_topic.get('paragraph', '')}\n{content}".strip()
            current_topic.setdefault("formulas", []).extend(formulas)
            current_topic.setdefault("figures", []).extend(figures)

    if current_topic:
        topics_structure.append(current_topic)

    topics = {"topics": topics_structure}
    cleaner = FilteringAndCleaning({"azure_result": {} })
    topics = cleaner.clean_topics(topics)
    return topics
