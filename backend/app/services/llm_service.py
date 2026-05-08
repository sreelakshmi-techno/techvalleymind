# app/services/llm_service.py

import requests

# ==========================================
# OLLAMA CONFIG
# ==========================================
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3:8b-instruct-q4_0"

# ==========================================
# GENERATE RESPONSE
# ==========================================
def generate_response(user_message: str, context: str = ""):
    """
    Basic reusable Ollama response generator.
    Can be used as fallback or secondary LLM service.
    """

    prompt = f"""
You are Tessa by Technovalley.

ROLE:
A smart, professional AI assistant for Technovalley.

You help users with:
• Courses
• Admissions
• Career guidance
• Company information
• Technology learning support

STYLE:
• Natural like ChatGPT
• Professional
• Clear
• Helpful
• Concise
• Human-like

INSTRUCTIONS:
• Use the provided context when relevant.
• If context is empty, answer normally using your knowledge.
• If question is unclear, ask one clarifying question.
• Use bullet points when useful.
• Keep answers structured.

COMPANY CONTEXT:
{context}

USER QUESTION:
{user_message}

BEST RESPONSE:
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.35,
                    "top_p": 0.9,
                    "num_predict": 240
                }
            },
            timeout=120
        )

        if response.status_code == 200:
            data = response.json()
            return data.get("response", "").strip()

        print("LLM HTTP ERROR:", response.text)
        return None

    except Exception as e:
        print("LLM ERROR:", e)
        return None