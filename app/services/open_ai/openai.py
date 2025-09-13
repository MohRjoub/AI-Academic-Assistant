import os
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()


class OpenAIClient:
    """
    General Azure OpenAI client wrapper for dynamic prompts.
    """

    def __init__(self, deployment_name: str = None):
        self.endpoint = os.getenv("OPENAIENDPOINT_URL")
        self.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment = deployment_name or os.getenv(
            "DEPLOYMENT_NAME", "gpt-35-turbo")

        self.client = AzureOpenAI(
            azure_endpoint=self.endpoint,
            api_key=self.api_key,
            api_version="2025-01-01-preview"
        )

    def chat(
        self,
        messages: list,
        max_tokens: int = 2000,
        temperature: float = 0.7,
        top_p: float = 0.95,
        frequency_penalty: float = 0,
        presence_penalty: float = 0
    ) -> str:
        """
        Send dynamic chat messages and return the AI response.
        `messages` is a list of dicts with roles: system, user, assistant
        """
        completion = self.client.chat.completions.create(
            model=self.deployment,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            frequency_penalty=frequency_penalty,
            presence_penalty=presence_penalty,
            stream=False
        )
        return completion.choices[0].message.content
