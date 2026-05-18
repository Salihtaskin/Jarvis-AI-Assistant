import json
from google import genai
from google.genai import types
from config.settings import GEMINI_API_KEY
from services.logger import logger

class AIRouter:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.client = None
        self.system_instruction = ""
        self._setup_model()

    def _setup_model(self):
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            return
        try:
            self.system_instruction = """
            You are the intent classification engine for an AI assistant.
            Analyze the user's prompt and determine the correct action to take.
            You MUST respond ONLY with a valid JSON object matching this schema:
            {
                "intent": "chat" | "weather" | "web_search" | "media_control" | "system_info" | "app_launch",
                "parameters": {
                    "city": "string (if intent is weather, else null)",
                    "query": "string (if intent is web_search, else null)",
                    "action": "play_pause" | "next" | "prev" | "vol_up" | "vol_down" | null (if intent is media_control),
                    "app_name": "string (if intent is app_launch, else null)",
                    "url": "string (if intent is app_launch and looks like a website, else null)"
                }
            }
            Do not include markdown blocks or any other text outside the JSON.
            """
            self.client = genai.Client(api_key=self.api_key)
        except Exception as e:
            logger.error(f"Failed to setup AI Router: {e}")

    def route_command(self, prompt: str) -> dict:
        """Classifies the prompt and returns a dict with intent and parameters."""
        if not self.client:
            return {"intent": "chat", "parameters": {}}

        try:
            response = self.client.models.generate_content(
                model='gemini-1.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    system_instruction=self.system_instruction
                )
            )
            
            response_text = ""
            try:
                if hasattr(response, "text") and response.text:
                    response_text = response.text
                else:
                    candidates = getattr(response, "candidates", None)
                    if candidates:
                        parts = candidates[0].content.parts
                        response_text = "".join(getattr(part, "text", "") for part in parts if hasattr(part, "text"))
            except Exception:
                pass

            if not response_text:
                raise ValueError("Empty response")

            data = json.loads(response_text)
            logger.debug(f"Router classification: {data}")
            return data
        except json.JSONDecodeError:
            logger.error(f"Router returned invalid JSON")
            return {"intent": "chat", "parameters": {}}
        except Exception as e:
            logger.error(f"Router classification failed: {e}")
            return {"intent": "chat", "parameters": {}}
