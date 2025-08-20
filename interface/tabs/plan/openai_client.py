"""
Module for generating study plans using OpenAI via Azure OpenAI Service.
Handles API key retrieval from Azure Key Vault and JSON plan generation.
"""
import os
import re
import json

from datetime import datetime
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from openai import AzureOpenAI

load_dotenv()

vault_url = os.getenv("VAULT_URL")
endpoint = os.getenv("ENDPOINT")
api_version = os.getenv("API_VERSION")
deployment = os.getenv("DEPLOYMENT")

credential = DefaultAzureCredential()
secret_client = SecretClient(vault_url=vault_url, credential=credential)
secret = secret_client.get_secret("OpenAI-API-Key")
api_key = secret.value

openai_client = AzureOpenAI(
    api_version=api_version,
    azure_endpoint=endpoint,
    api_key=api_key
)

def generate_study_plan_with_ai(subject, duration_days, hours_per_day, goals, topics):
    """
    Generate a structured study plan for a given subject using Azure OpenAI.

    Args:
        subject (str): The subject to study.
        duration_days (int): Number of days for the study plan.
        hours_per_day (int or float): Study hours per day.
        goals (str): Goals for the study plan.
        topics (list of str): List of topics to cover.

    Returns:
        dict: A dictionary containing the study plan with days, dates, topics,
              activities, and metadata like subject, duration, daily hours, goals,
              and generation date.
    """
    prompt = f"""
    Create a {duration_days}-day study plan for {subject}.
    Daily study time: {hours_per_day} hours.
    Topics to cover: {', '.join(topics)}.
    Goals: {goals}.
    Starting from today, {datetime.now().strftime('%Y-%m-%d')}.

    Return the plan as a JSON object with these keys:
    - "days": list of objects, each containing:
        - "day": number
        - "date": string (YYYY-MM-DD)
        - "topics": list of strings
        - "activities": list of strings
    """

    response = openai_client.chat.completions.create(
        model=deployment,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict AI study planner. "
                    "Your task is to generate structured study plans only in valid JSON format. "
                    "Do not include explanations, apologies, or extra text. "
                    "Ensure that the JSON can be parsed without errors. "
                    "Dates should be consecutive starting from today."
                    "Ensure the plan is realistic and achievable."
                    "If the topics is less than the duration, add exercises or review sessions."
                    "If the topics are more than the duration, prioritize the most important ones."
                    "If the topic needs more than one day, split it into multiple days."
                )
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    plan_json = response.choices[0].message.content
    plan_json_text = plan_json.strip()

    if plan_json_text.startswith("```"):
        plan_json_text = re.sub(r"^```[a-z]*\n", "", plan_json_text)
        plan_json_text = re.sub(r"\n```$", "", plan_json_text)

    plan_data = json.loads(plan_json_text)
    plan_data['subject'] = subject
    plan_data['duration'] = f"{duration_days} days"
    plan_data['daily_hours'] = hours_per_day
    plan_data['goals'] = goals
    plan_data['generated_date'] = datetime.now().strftime("%Y-%m-%d")

    return plan_data
