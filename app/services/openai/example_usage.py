"""Minimal examples for the OpenAIClient wrapper."""
import os
from openai_client import OpenAIClient


def main() -> None:
    """Run a few sample calls against the OpenAIClient."""
    # Load API key from environment variable
    api_key = os.getenv("OPENAI_API_KEY")

    client = OpenAIClient(api_key=api_key, model="gpt-3.5-turbo")

    # Example 1: Using chat() with prepared messages
    messages = [
        client.create_system_message("You are a helpful assistant."),
        client.create_user_message(
            "Explain quantum computing in simple terms."),
    ]
    response1 = client.chat(messages)
    print("Example 1 Response:", response1)

    # Example 2: Using simple_prompt() for quick questions
    response2 = client.simple_prompt("What is the capital of France?")
    print("Example 2 Response:", response2)

    # Example 3: More detailed chat with custom parameters
    messages = [
        client.create_system_message("You are a friendly assistant."),
        client.create_user_message("Write a short poem about autumn."),
    ]
    response3 = client.chat(messages, temperature=0.9, max_tokens=150)
    print("Example 3 Response:", response3)


if __name__ == "__main__":
    main()
