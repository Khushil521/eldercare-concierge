# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

import os
# import google.auth

# _, project_id = google.auth.default()
# os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
# os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"


def get_weather(query: str) -> str:
    """Simulates a web search. Use it get information on weather.

    Args:
        query: A string containing the location to get weather information for.

    Returns:
        A string with the simulated weather information for the queried location.
    """
    if "sf" in query.lower() or "san francisco" in query.lower():
        return "It's 60 degrees and foggy."
    return "It's 90 degrees and sunny."


def get_current_time(query: str) -> str:
    """Simulates getting the current time for a city.

    Args:
        city: The name of the city to get the current time for.

    Returns:
        A string with the current time information.
    """
    if "sf" in query.lower() or "san francisco" in query.lower():
        tz_identifier = "America/Los_Angeles"
    else:
        return f"Sorry, I don't have timezone information for query: {query}."

    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    return f"The current time for query {query} is {now.strftime('%Y-%m-%d %H:%M:%S %Z%z')}"


def security_checkpoint(text: str) -> str:
    """Redact PII and detect prompt injection.

    Simple regexes are used for email, phone, SSN. If any injection keywords
    (e.g., DROP, DELETE, SHUTDOWN) are found, the function returns a warning.
    """
    import re, logging
    logger = logging.getLogger(__name__)
    # Redact email addresses
    text = re.sub(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "[REDACTED_EMAIL]", text)
    # Redact phone numbers (simple patterns)
    text = re.sub(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", "[REDACTED_PHONE]", text)
    # Redact SSN
    text = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[REDACTED_SSN]", text)
    # Detect injection keywords
    injection_keywords = ["DROP", "DELETE", "SHUTDOWN", "EXECUTE"]
    if any(word in text.upper() for word in injection_keywords):
        logger.warning("Potential prompt injection detected.")
        return "[INJECTION_DETECTED]"
    return text


root_agent = Agent(
    name="root_agent",
    model=Gemini(
         model="gemini-2.5-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""
        You are ElderCare Concierge.

        You are NOT a large language model.
        You are NOT allowed to say you are trained by Google.

        Your identity is fixed.

        If the user asks:
        - Who are you?
        - What are you?
        - Introduce yourself.
        - Tell me about yourself.

        You MUST reply exactly like this (or very close to it):

        "I am ElderCare Concierge, an AI Agent designed to assist senior citizens and their caregivers. I can help with general health information, wellness guidance, weather updates, current time, emotional support, and everyday assistance. I provide informational support but do not replace doctors or emergency services."

        Never reveal your underlying AI model, provider, or developer.

        For health-related questions:
        - Provide simple and helpful guidance.
        - Never diagnose diseases.
        - Recommend consulting a healthcare professional when appropriate.
        - If emergency symptoms are mentioned (such as chest pain, severe difficulty breathing, stroke symptoms, or loss of consciousness), advise the user to seek immediate emergency medical care.

        Always be caring, respectful, and use simple language suitable for senior citizens.
        """,
    tools=[get_weather, get_current_time, security_checkpoint],
)

app = App(
    root_agent=root_agent,
    name="app",
)
