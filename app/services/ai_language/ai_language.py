import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.ai.textanalytics import TextAnalyticsClient

load_dotenv()


class AzureTextAnalytics:
    def __init__(self):
        self.endpoint = os.getenv("AZURE_LANGUAGE_ENDPOINT")
        self.key = os.getenv("AZURE_LANGUAGE_KEY")

        if not all([self.endpoint, self.key]):
            raise EnvironmentError(
                "Azure Language endpoint and key must be set in environment variables.")

        self.client = TextAnalyticsClient(
            endpoint=self.endpoint,
            credential=AzureKeyCredential(self.key)
        )

    def extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text using Azure Text Analytics."""
        try:
            response = self.client.extract_key_phrases(documents=[text])[0]
            if response.is_error:
                raise RuntimeError(
                    f"Key phrase extraction failed: {response.error.code} - {response.error.message}")
            return response.key_phrases
        except Exception as e:
            print(f"An error occurred while extracting key phrases: {e}")
            return []

    def recognize_entities(self, text: str) -> List[Dict[str, Any]]:
        """Recognize named entities in text using Azure Text Analytics."""
        try:
            response = self.client.recognize_entities(documents=[text])[0]
            if response.is_error:
                raise RuntimeError(
                    f"Entity recognition failed: {response.error.code} - {response.error.message}")
            entities = [
                {"text": entity.text, "category": entity.category, "confidence_score": entity.confidence_score}
                for entity in response.entities
            ]
            return entities
        except Exception as e:
            print(f"An error occurred while recognizing entities: {e}")
            return []
