import os
import json
import logging
import time
from typing import Dict, Any
from openai import OpenAI

# --- Logging ---
BASE_DIR = os.path.dirname(__file__)
LOG_FILE = os.path.join(BASE_DIR, "generation.log")
logging.basicConfig(filename=LOG_FILE, level=logging.ERROR,
                    format="%(asctime)s [%(levelname)s] %(message)s")

# --- Sections to generate ---
SECTIONS: Dict[str, str] = {
    "bio": "Write a short bio including their work and interests (2-3 sentences).",
    "reputation": "Describe how the world sees them (1-2 sentences).",
    "values": "Describe what they care about, their principles, and morals, the way they see things. (1-2 sentences).",
    "goal": "Describe who they want to be, where they want to go, or what they want to achieve (1 sentence).",
    "world": "Describe where they are, what their life is like (1-2 sentences).",
    "notes": "Add any additional notes you would like to include (optional, 1-2 sentences).",
    "short_term": "Describe what they want or plan to do in the short term (1-2 sentences).",
    "mid_term": "Describe what they want or plan to do in the mid term (1-2 sentences).",
    "long_term": "Describe what they want or plan to do in the long term (1-2 sentences)."
}

# --- Generate raw text ---
def generate_text(prompt: str, model: str = "gpt-4o-mini", temperature: float = 0.7, max_tokens: int = 256) -> str:
    client = OpenAI(base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:1234/v1"),
                    api_key=os.getenv("OPENAI_API_KEY", "lm-studio"))
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a game engine. Write concise, effective descriptions, instructions, and new information. Do not repeat yourself, be clear and to the point."},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return resp.choices[0].message.content or ""

# --- Build prompt ---
def build_prompt(context: Dict[str, Any], section: str, instruction: str) -> str:
    prev = {k: v for k, v in context.items() if k not in ["name", "age", "traits"]}
    base = f"""
You are creating a detailed character profile. Do not restate the information already provided, you should ONLY expand what's there or add new details.
This character is going to be used for a broad, vaguely middle ages style fantasy setting.

Character info:
- Name: {context.get('name')}
- Age: {context.get('age')}
- Traits (value and descriptor): {json.dumps(context.get('traits', {}), ensure_ascii=False)}

Sections already generated:
{json.dumps(prev, ensure_ascii=False)}

Now: {instruction}

Respond ONLY as JSON in the form: {{"{section}": "..."}}
"""
    return base.strip()

# --- Profile generator ---
def generate_profile(char_data: Dict[str, Any], retries: int = 3, delay: float = 1.5, model: str = "gpt-4o-mini") -> Dict[str, str]:
    results: Dict[str, str] = {}
    context: Dict[str, Any] = {
        "name": char_data.get("name", "Unnamed"),
        "age": char_data.get("age", "Unknown"),
        "traits": char_data.get("traits", {}),
    }

    for key, instruction in SECTIONS.items():
        for attempt in range(retries):
            try:
                prompt = build_prompt(context, key, instruction)
                raw = generate_text(prompt, model=model)

                # Ensure proper JSON parsing
                try:
                    data = json.loads(raw)
                except json.JSONDecodeError:
                    data = {key: raw.strip()}  # fallback if it's not valid JSON

                section_text = str(data.get(key, raw)).strip()
                results[key] = section_text
                context[key] = section_text
                break
            except Exception as e:
                logging.error(f"Failed to generate {key} (attempt {attempt+1}): {e}")
                time.sleep(delay)
        else:
            results[key] = f"Unknown {key}."
            context[key] = results[key]

    return results
