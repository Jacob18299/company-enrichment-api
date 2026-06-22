"""
enrich.py - the AI part.

It takes the raw factual text we pulled from Wikipedia and asks a local model
(via Ollama) to turn it into a clean, structured business brief: a summary,
the industry, a few key points, and a one-line pitch.

We ask Ollama to reply in JSON format (it has a built-in option for this),
which makes the output reliable enough to drop straight into our API response.
"""

from __future__ import annotations

import json
import os

import requests

# Ollama runs locally and exposes a simple HTTP API.
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
CHAT_MODEL = os.environ.get("CHAT_MODEL", "llama3:8b")


PROMPT_TEMPLATE = """You are a research assistant. Using ONLY the factual text
below, produce a short business brief about "{query}".

Reply with a JSON object containing exactly these keys:
- "summary": one or two sentences on what this is.
- "industry": the field or sector it belongs to (a few words).
- "key_points": an array of 2 to 4 short notable facts.
- "elevator_pitch": a single punchy sentence positioning it.

Do not invent facts that are not supported by the text.

FACTUAL TEXT:
{context}
"""


def build_brief(query: str, context: str) -> dict:
    """Send the facts to the local model and get back a structured brief."""
    prompt = PROMPT_TEMPLATE.format(query=query, context=context)

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": CHAT_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json",  # ask Ollama to guarantee valid JSON back
        },
        timeout=120,
    )
    response.raise_for_status()

    # Ollama puts the model's text in the "response" field.
    raw = response.json().get("response", "{}")
    data = json.loads(raw)

    # Be defensive about missing keys so the API never crashes on odd output.
    return {
        "summary": str(data.get("summary", "")).strip(),
        "industry": str(data.get("industry", "")).strip(),
        "key_points": [
            str(p).strip() for p in data.get("key_points", []) if str(p).strip()
        ],
        "elevator_pitch": str(data.get("elevator_pitch", "")).strip(),
    }
