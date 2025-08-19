# app/services/openai/openai_client.py
import os
import re
import json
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
    prompt = f"""
    Create a {duration_days}-day study plan for {subject}.
    Daily study time: {hours_per_day} hours.
    Topics to cover: {', '.join(topics)}.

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
            {"role": "system", "content": "You are an AI study planner that outputs JSON."},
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

    return plan_data