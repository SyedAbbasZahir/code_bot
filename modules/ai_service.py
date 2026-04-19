import openai
from config import OPENAI_API_KEY, MODEL_NAME

SYSTEM_PROMPTS = {
    "generation": "You are an expert Python developer. Generate clean, PEP-8 compliant, production-ready Python code. Only output the code block unless explanations are requested. Include docstrings and comments.",
    "analysis": "You are a senior Python architect. Analyze the provided code. Return sections: 1. Complexity/O(N), 2. Code Smells, 3. Security Risks, 4. Optimization Suggestions. Keep it structured and concise.",
    "errors": "You are a Python debugger. Analyze the provided error/code. Explain the exact cause, provide the corrected code, and list 3 best practices to prevent it. Output in markdown."
}

class AIService:
    def __init__(self, api_key=None):
        self.api_key = api_key or OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=self.api_key)

    def query(self, mode: str, user_input: str) -> str:
        try:
            resp = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPTS[mode]},
                    {"role": "user", "content": user_input}
                ],
                temperature=0.2
            )
            return resp.choices[0].message.content
        except Exception as e:
            return f"⚠️ AI Error: {str(e)}"