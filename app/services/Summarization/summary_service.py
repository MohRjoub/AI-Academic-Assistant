"""Provides extractive and abstractive summarization using Azure AI Language APIs."""
import os
from typing import Literal, Union, List
from azure.core.credentials import AzureKeyCredential
from azure.ai.textanalytics import TextAnalyticsClient
from azure.ai.textanalytics import ExtractiveSummaryAction, AbstractiveSummaryAction
MIN_INPUT_CHARS = int(os.getenv("SUMMARY_MIN_INPUT_CHARS", "100"))
API_VERSION = os.getenv("AZURE_LANGUAGE_API_VERSION")
Mode = Literal["extractive", "abstractive"]

class SummaryService:
    """Provides methods for extractive and abstractive summarization using Azure AI Language."""

    def __init__(self, endpoint: str, key: str):
        self.client = TextAnalyticsClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key),
            api_version=API_VERSION
        )

    @staticmethod
    def _validate_text(text: str) -> None:
        if text is None:
            raise ValueError("Text cannot be None.")
        if not isinstance(text, str):
            raise TypeError("Text must be a string.")
        compact = text.strip()
        if not compact:
            raise ValueError("Text cannot be empty or whitespace.")
        if len(compact) < MIN_INPUT_CHARS:
            raise ValueError(
                f"Text is too short for summarization (min {MIN_INPUT_CHARS} chars).")

    def _summarize(
        self,
        text: str,
        language: str,
        mode: Mode,
        sentence_count: int = 3,
    ) -> Union[List[str], str]:
        """Shared implementation for extractive/abstractive summarization."""
        self._validate_text(text)
        if mode == "extractive" and sentence_count < 1:
            raise ValueError("sentence_count must be >= 1.")

        actions = (
            [ExtractiveSummaryAction(max_sentence_count=sentence_count)]
            if mode == "extractive"
            else [AbstractiveSummaryAction()]
        )

        try:
            poller = self.client.begin_analyze_actions(
                documents=[{"id": "1", "text": text, "language": language}],
                actions=actions,
                show_stats=False,
            )
            result = poller.result()
            action_result = list(result)[0][0]
        except Exception as e:
            raise RuntimeError(
                f"Azure summarization service call failed ({mode}): {e}") from e

        if action_result.is_error:
            raise RuntimeError(
                f"{mode.capitalize()} summarization failed: {action_result.error.message}")

        if mode == "extractive":
            return [s.text for s in action_result.sentences][:sentence_count]
        else:
            return " ".join(s.text for s in action_result.summaries)

    def summarize_extractive(self, text: str,
                             language: str = "en", sentence_count: int = 3) -> List[str]:
        """Pick up to `sentence_count` key sentences from the original text (no rephrasing)."""
        return self._summarize(text, language, mode="extractive", sentence_count=sentence_count)


    def summarize_abstractive(self, text: str, language: str = "en") -> str:
        """Write a short summary in new words (may combine ideas)."""
        return self._summarize(text, language, mode="abstractive")