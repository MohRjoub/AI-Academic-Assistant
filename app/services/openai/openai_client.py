"""Lightweight OpenAI chat client wrapper."""
from typing import List, Dict, Optional
import openai


class OpenAIClient:
    """Thin wrapper around the OpenAI Python SDK (v1.x)."""

    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        """
        Initialize the OpenAI client.

        :param api_key: OpenAI API key string
        :param model: Model name, e.g., "gpt-3.5-turbo" or "gpt-4"
        """
        self.api_key = api_key
        self.model = model
        openai.api_key = self.api_key

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 500,
        top_p: float = 1.0,
        frequency_penalty: float = 0.0,
        presence_penalty: float = 0.0,
        stop: Optional[List[str]] = None,
    ) -> str:
        """
        Send chat completion request.

        :param messages: Chat messages (list of dicts)
        :return: Assistant reply text
        """
        try:
            response = openai.ChatCompletion.create(        # pylint: disable=no-member
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=top_p,
                frequency_penalty=frequency_penalty,
                presence_penalty=presence_penalty,
                stop=stop,
            )
            return response.choices[0].message["content"].strip()
        except Exception as e:
            return "Error during OpenAI API request."

    def simple_prompt(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> str:
        """
        Simplified interface to send a user prompt as a chat message.

        :param prompt: User prompt string
        :return: Assistant reply text
        """
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ]
        return self.chat(
            messages,
            temperature=temperature,
            max_tokens=max_tokens)

    def create_system_message(self, content: str) -> Dict[str, str]:
        """
        Helper to create a system role message.

        :param content: System message content
        """
        return {"role": "system", "content": content}

    def create_user_message(self, content: str) -> Dict[str, str]:
        """
        Helper to create a user role message.

        :param content: User message content
        """
        return {"role": "user", "content": content}

    def create_assistant_message(self, content: str) -> Dict[str, str]:
        """
        Helper to create an assistant role message.

        :param content: Assistant message content
        """
        return {"role": "assistant", "content": content}
