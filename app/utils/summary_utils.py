"""Shared utilities for summarization functionality."""
import os
import sys
from typing import Any, Dict, List

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from app.bootstrap.summary_factory import build_summary_service
    from app.services.Summarization.topic_summarizer import TopicSummarizer
    SUMMARIZATION_AVAILABLE = True
except ImportError:
    SUMMARIZATION_AVAILABLE = False
    print("Summarization services not available")

def summarize_topics(topics_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Summarize topics using the summarization service."""
    if not SUMMARIZATION_AVAILABLE:
        print("Summarization services not available - using original text")
        return topics_data

    try:
        service = build_summary_service()
        adapter = TopicSummarizer(service)
        data_to_summarize = {"topics": topics_data}
        summarized_data = adapter.run(data_to_summarize)

        return summarized_data.get("topics", topics_data)

    except Exception as e:
        print(f"Summarization failed: {e}")
        return topics_data


def simple_summarize_text(text: str, max_length: int = 300) -> str:
    """Simple text summarization if automatic summarization fails."""
    if not text or len(text) < 50:
        return text
    sentences = text.split('. ')
    if len(sentences) > 2:
        return '. '.join(sentences[:3]) + '.'
    else:
        return text
