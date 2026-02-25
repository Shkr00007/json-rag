import requests
import json
import re

OLLAMA_URL = "http://ollama-sales.mobiusdtaas.ai/api/generate"
MODEL = "llama3.2:latest"


def _extract_json_block(text: str):
    """
    Extract the first JSON object from text.
    Returns dict or None.
    """
    if not text:
        return None

    # Remove code fences if present
    text = text.strip()
    text = text.replace("```json", "").replace("```", "").strip()

    # Regex to extract JSON object
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None

    try:
        return json.loads(match.group())
    except json.JSONDecodeError:
        return None


def extract_patient_identifier(user_input: str):
    """
    Extract patient_id or patient_name from user input.
    Always returns a dict with keys:
    - patient_id
    - patient_name
    """

    prompt = f"""
Extract patient identifier from the input.

Rules:
- If a patient ID is present, return it as patient_id.
- If a patient name is present, return it as patient_name.
- Do NOT guess.
- Return ONLY valid JSON.
- Use null if not present.

Example:
Input: PAT010
Output: {{ "patient_id": "PAT010", "patient_name": null }}

Input:
{user_input}

JSON:
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=30
    )

    raw = response.json()

    # Extract text safely
    text = ""
    if "response" in raw:
        text = raw["response"]
    elif "message" in raw and "content" in raw["message"]:
        text = raw["message"]["content"]

    parsed = _extract_json_block(text)

    if not parsed:
        # Safe fallback — treat input as direct ID or name
        return {
            "patient_id": user_input if user_input.isalnum() else None,
            "patient_name": None if user_input.isalnum() else user_input
        }

    return {
        "patient_id": parsed.get("patient_id"),
        "patient_name": parsed.get("patient_name")
    }
