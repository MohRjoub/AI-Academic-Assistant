"""Provides topic summarization with concise outputs."""
from typing import Any, Dict
from app.services.Summarization.summary_service import SummaryService
import re

class TopicSummarizer:
    def __init__(self, summary_service: SummaryService):
        self.service = summary_service


    def _clean_extracted_text(self, text: str) -> str:
        if not text:
            return text

        words = text.split()
        cleaned_words = []
        for word in words:
            if not cleaned_words or word != cleaned_words[-1]:
                cleaned_words.append(word)

        cleaned_text = ' '.join(cleaned_words)

        cleaned_text = re.sub(r'[^\w\s.,;:-]', ' ', cleaned_text)
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()

        return cleaned_text

    def _generate_concise_summary(self, text: str, max_length: int = 300) -> str:
        if not text or len(text) < 30:
            return text[:80] + "..." if len(text) > 80 else text

        try:
            cleaned_text = self._clean_extracted_text(text)



            summary = self.service.summarize_abstractive(cleaned_text)

            if len(summary) > max_length:
                sentences = summary.split('. ')
                if len(sentences) > 1:
                    summary = '. '.join(sentences[:2]) + '.'
                else:
                    summary = summary[:max_length]

            return summary

        except Exception as e:
            print(f"Concise summarization failed: {e}")
            return self._clean_extracted_text(text)

    def _summarize_leaf_node(self, node: Dict[str, Any]) -> None:
        text = node.get("paragraph", "")
        if text and len(text) > 30:
            try:
                node["summary"] = self._generate_concise_summary(text)
                node["summary_mode"] = "abstractive_concise"
            except Exception as e:
                print(f"Leaf node summarization failed: {e}")
                node["summary"] = text[:80] + "..." if len(text) > 80 else text
                node["summary_mode"] = "original_text"
        else:
            node["summary"] = text
            node["summary_mode"] = "original_text"

    def _summarize_topic_node(self, node: Dict[str, Any]) -> None:
        subtopics = node.get("subtopics", [])
        for subtopic in subtopics:
            self.summarize_node(subtopic)

        subtexts = []
        for subtopic in subtopics:
            if subtopic.get("summary"):
                subtexts.append(subtopic["summary"])
            elif subtopic.get("paragraph"):
                subtexts.append(subtopic.get("paragraph", ""))

        combined_text = " ".join(subtexts)
        if combined_text and len(combined_text) > 50:
            try:
                node["summary"] = self._generate_concise_summary(combined_text, 150)
                node["summary_mode"] = "abstractive_concise"
            except Exception as e:
                print(f"Topic node summarization failed: {e}")
                node["summary"] = combined_text[:80] + "..."
                node["summary_mode"] = "truncated_text"
        else:
            node["summary"] = combined_text
            node["summary_mode"] = "original_text"

    def summarize_node(self, node: Dict[str, Any]) -> None:
        if node.get("subtopics"):
            self._summarize_topic_node(node)
        else:
            self._summarize_leaf_node(node)

    def run(self, data: Dict[str, Any]) -> Dict[str, Any]:
        for topic in data.get("topics", []):
            self.summarize_node(topic)

        return data