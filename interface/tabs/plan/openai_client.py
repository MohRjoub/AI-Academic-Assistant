import os
import re
import json
from datetime import datetime
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
api_key = os.getenv("AZURE_OPENAI_KEY")
api_version = os.getenv("AZURE_OPENAI_API_VERSION")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

if not endpoint or not api_key or not api_version or not deployment:
    raise ValueError("Missing one of AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, AZURE_OPENAI_API_VERSION, or AZURE_OPENAI_DEPLOYMENT in .env")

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
                    "Generate structured study plans only in valid JSON format. "
                    "Dates should be consecutive starting from today."
                    "Ensure plan is realistic and achievable."
                )
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    plan_json = response.choices[0].message.content.strip()

    if plan_json.startswith("```"):
        plan_json = re.sub(r"^```[a-z]*\n", "", plan_json)
        plan_json = re.sub(r"\n```$", "", plan_json)

    plan_data = json.loads(plan_json)
    plan_data['subject'] = subject
    plan_data['duration'] = f"{duration_days} days"
    plan_data['daily_hours'] = hours_per_day
    plan_data['goals'] = goals
    plan_data['generated_date'] = datetime.now().strftime("%Y-%m-%d")

    return plan_data
