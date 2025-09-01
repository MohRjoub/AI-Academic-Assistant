"""
topic_summarizer.py

Provides the TopicSummarizer class, which summarizes structured JSON data:
- Summarizes each subtopic paragraph with extractive summarization.
- Rolls up topic summaries from subtopic paragraphs using abstractive summarization
(with extractive fallback).
"""
from __future__ import annotations
from typing import Any, List, Dict, Optional


class TopicSummarizer:
    """
   Goes through your topics/subtopics tree and:
      - summarizes each subtopic's paragraph (extractive)
      - summarizes each topic by rolling up all its subtopic paragraphs
        (abstractive; fallback to extractive)
    """

    def __init__(self, service):
        self.service = service

    def _text(self, node: Dict[str, Any]) -> str:
        """Fetch paragraph text from a node (topic/subtopic)."""
        # multiple paragraphs, join them here .
        return (node.get("paragraph") or "").strip()

    def _summarize_subtopic(self, node: Dict[str, Any], sentence_count: int = 3) -> Optional[str]:
        """Extractive summary for a single subtopic paragraph."""
        text = self._text(node)
        if not text:
            return None
        try:
            sentences = self.service.summarize_extractive(
                text, sentence_count=sentence_count)
            node["summary"] = sentences  # keep as list of sentences (faithful)
            return text  # return raw text for topic roll-up
        except Exception as e:
            node["summary_error"] = str(e)
            return None

    def _summarize_topic_from_subtopics(self, node: Dict[str, Any]) -> None:
        """
        Topic roll-up: concatenate subtopic paragraphs, prefer abstractive;
        fallback to extractive if abstractive not produced.
        """
        subtopics: List[Dict[str, Any]] = node.get("subtopics", []) or []
        # 1) summarize subtopics (extractive) AND collect their raw paragraphs
        sub_paragraphs: List[str] = []
        for st in subtopics:
            # recurse first (if there’s deeper nesting)
            self.summarize_node(st)
            # summarize this subtopic (leaf behavior)
            text = self._text(st)
            if text:
                self._summarize_subtopic(st)
                sub_paragraphs.append(text)

        # 2) choose the roll-up input
        if sub_paragraphs:
            combined = "\n\n".join(sub_paragraphs)
        else:
            # no subtopics (or no text in them) → fallback to the topic's own paragraph
            combined = self._text(node)

        if not combined:
            node["summary"] = ""
            return

        # 3) abstractive preferred, extractive fallback
        try:
            abstr = self.service.summarize_abstractive(combined)
        except Exception as e:
            node["summary_error"] = f"abstractive_failed: {e}"
            abstr = ""

        if abstr:
            node["summary"] = abstr  # a single string (nice prose)
            node["summary_mode"] = "abstractive_from_subtopic_paragraphs"
        else:
            try:
                ex = self.service.summarize_extractive(
                    combined, sentence_count=5)
                node["summary"] = " ".join(ex)
                node["summary_mode"] = "extractive_fallback_from_subtopic_paragraphs"
            except Exception as e:
                node["summary_error"] = f"extractive_fallback_failed: {e}"
                node["summary"] = ""

    def summarize_node(self, node: Dict[str, Any]) -> None:
        """Summarize a node appropriately based on presence of subtopics."""
        subtopics = node.get("subtopics", []) or []
        if subtopics:
            # topic behavior (roll-up from children)
            self._summarize_topic_from_subtopics(node)
        else:
            # leaf (subtopic) behavior — extractive on its own paragraph
            text = self._text(node)
            if text:
                try:
                    sentences = self.service.summarize_extractive(
                        text, sentence_count=3)
                    node["summary"] = sentences
                    node["summary_mode"] = "extractive_leaf"
                except Exception as e:
                    node["summary_error"] = str(e)
                    node["summary"] = ""

    def run(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Entry point for the whole JSON payload."""
        for topic in data.get("topics", []):
            self.summarize_node(topic)
        return data
