"""Provides extractive and abstractive summarization using Azure AI Language APIs."""
import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.core.credentials import AzureKeyCredential
from azure.ai.textanalytics import TextAnalyticsClient
from azure.ai.textanalytics import ExtractiveSummaryAction
from azure.ai.textanalytics import AbstractiveSummaryAction

MIN_INPUT_CHARS = int(
    os.getenv("SUMMARY_MIN_INPUT_CHARS", "10"))
DEFAULT_LANGUAGE_API_VERSION = os.getenv(
    "AZURE_LANGUAGE_API_VERSION")


class CredentialLoader:
    """Loads Azure Language service credentials from Key Vault."""

    def __init__(self, vault_url: str):
        self.client = SecretClient(
            vault_url=vault_url, credential=DefaultAzureCredential())

    def get_language_credentials(self) -> tuple[str, str]:
        """
        Get the Azure Language service endpoint and key from Key Vault.

        Returns:
            tuple[str, str]: A tuple containing the endpoint and key.
        """
        key = self.client.get_secret("AzureLanguageKey").value
        endpoint = self.client.get_secret("AzureLanguageEndpoint").value
        return endpoint, key


class SummaryService:
    """Provides methods for extractive and abstractive summarization using Azure AI Language."""

    def __init__(self, endpoint: str, key: str):
        self.client = TextAnalyticsClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key),
            api_version=DEFAULT_LANGUAGE_API_VERSION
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

    def summarize_extractive(
        self,
        text: str,
        language: str = "en",
        sentence_count: int = 3,
    ) -> list[str]:
        """Returns key sentences from the input text using extractive summarization."""
        self._validate_text(text)
        if sentence_count < 1:
            raise ValueError("sentence_count must be >= 1.")

        poller = self.client.begin_analyze_actions(
            documents=[{"id": "1", "text": text, "language": language}],
            actions=[ExtractiveSummaryAction(
                max_sentence_count=sentence_count)],
            show_stats=False,
        )
        result = poller.result()
        action_result = list(result)[0][0]
        if action_result.is_error:
            raise RuntimeError(
                f"Extractive summarization failed: {action_result.error.message}")
        # SDK already ranks sentences; trim to requested count just in case
        return [sentence.text for sentence in action_result.sentences][:sentence_count]

    def summarize_abstractive(self, text: str, language: str = "en") -> str:
        """
        Generate an abstractive summary of the input text.

        Args:
            text (str): The input text to summarize.
            language (str, optional): Language code. Defaults to "en".

        Returns:
            str: The abstractive summary text.
        """
        poller = self.client.begin_analyze_actions(
            documents=[{"id": "1", "text": text, "language": language}],
            actions=[AbstractiveSummaryAction()]
        )
        result = poller.result()
        action_result = list(result)[0][0]
        if action_result.is_error:
            raise RuntimeError(
                f"Abstractive summarization failed: {action_result.error.message}")
        return " ".join([summary.text for summary in action_result.summaries])


def initialize_summary_service() -> SummaryService:
    """
    Initialize the SummaryService using credentials from environment variables or Key Vault.

    Returns:
        SummaryService: An initialized SummaryService instance.
    """
    load_dotenv()
    vault_url = os.getenv("VAULT_URL")
    loader = CredentialLoader(vault_url)
    endpoint, key = loader.get_language_credentials()
    return SummaryService(endpoint, key)
