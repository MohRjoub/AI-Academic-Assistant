"""topics_extraction.py

Extracts topics and subtopics from styled JSON paragraph data.
"""

import json
from typing import Optional, Dict, Any, List
from connect_style import merge_styles


def process_paragraph(current_topic: Dict[str, Any], content: str, styles: List[dict]) -> None:
    """
    Process a paragraph block and attach it to the current topic.

    Args:
        current_topic (dict): The current topic dictionary being built.
        content (str): The paragraph text.
        styles (list): List of style dictionaries for the paragraph.
    """
    has_emphasis = any(
        style.get("fontWeight") == "bold"
        or style.get("fontStyle") == "italic"
        or (
            "backgroundColor" in style
            and style["backgroundColor"] not in ["#fefefe", "#ffffff"]
        )
        for style in styles
    )

    if has_emphasis:
        current_topic["subtopics"].append({"content": content, "paragraph": ""})
        return

    if current_topic["subtopics"]:
        last_subtopic = current_topic["subtopics"][-1]
        last_subtopic["paragraph"] = f"{last_subtopic.get('paragraph', '')} {content}".strip()
    else:
        current_topic["paragraph"] = f"{current_topic.get('paragraph', '')} {content}".strip()


def extract_topics(file: str) -> Dict[str, Any]:
    """
    Extract topics and subtopics from a structured JSON file.

    Args:
        file_path (str): Path to the JSON file.

    Returns:
        dict: A dictionary containing topics and their subtopics.
    """
    data = merge_styles(file)["paragraphs"]

    topics_structure: List[dict] = []
    current_topic: Optional[dict] = None

    for block in data:
        role = block.get("role", "")
        content = block.get("content", "").strip()
        styles = block.get("styles", [])

        if role == "sectionHeading":
            if current_topic:
                topics_structure.append(current_topic)
            current_topic = {"content": content, "subtopics": []}

        elif role == "paragraph" and isinstance(current_topic, dict):
            process_paragraph(current_topic, content, styles)

    if current_topic:
        topics_structure.append(current_topic)

    return {"topics": topics_structure}
