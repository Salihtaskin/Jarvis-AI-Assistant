from google import genai
from google.genai import types
from config.settings import GEMINI_API_KEY
from services.logger import logger
from services.memory_service import MemoryService

class GeminiClient:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.memory = MemoryService()
        self.client = None
        self._setup_client()

    def _setup_client(self):
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            logger.warning("Gemini API key is not set. Chat features will be disabled.")
            self.client = None
            return

        try:
            self.client = genai.Client(api_key=self.api_key)
            logger.info("Gemini client initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            self.client = None

    def _extract_response_text(self, response) -> str:
        try:
            if hasattr(response, "text") and response.text:
                return response.text
        except Exception:
            pass

        try:
            candidates = getattr(response, "candidates", None)
            if candidates:
                parts = candidates[0].content.parts
                return "".join(getattr(part, "text", "") for part in parts if hasattr(part, "text"))
        except Exception:
            pass

        return "I received an empty or blocked response from Gemini."

    def get_chat_session(self):
        """Creates a chat session loaded with recent history."""
        client = self.client
        if not client:
            return None
        
        config = types.GenerateContentConfig(
            system_instruction="You are Jarvis, a highly intelligent, concise, and helpful desktop AI assistant. Your responses should be professional and clear.",
            safety_settings=[
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_NONE),
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_NONE)
            ]
        )

        try:
            history = self.memory.get_recent_history(limit=10)
            valid_history: list[types.ContentOrDict] = []
            for msg in history:
                role = "user" if msg['role'] == "user" else "model"
                valid_history.append({"role": role, "parts": [{"text": msg['parts'][0]}]})
                
            return client.chats.create(model="gemini-2.0-flash-lite", config=config, history=valid_history)
        except Exception as e:
            logger.error(f"Failed to start chat session: {e}")
            return client.chats.create(model="gemini-2.0-flash-lite", config=config)

    def generate_response(self, prompt: str, save_to_memory: bool = True) -> str:
        """Generates a response for a given prompt."""
        if not self.client:
            return "I'm sorry, my AI processing core is currently offline. Please check the API key."

        try:
            if save_to_memory:
                self.memory.add_message("user", prompt)

            chat = self.get_chat_session()
            if not chat:
                return "Error initializing chat session."

            response = chat.send_message(prompt)
            
            text = self._extract_response_text(response)
            
            if save_to_memory:
                self.memory.add_message("model", text)

            return text
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            return f"I encountered an error processing your request: {str(e)}"

    def generate_response_stream(self, prompt: str, save_to_memory: bool = True):
        """Generates a streaming response for a given prompt."""
        if not self.client:
            yield "I'm sorry, my AI processing core is currently offline. Please check the API key."
            return

        try:
            if save_to_memory:
                self.memory.add_message("user", prompt)

            chat = self.get_chat_session()
            if not chat:
                yield "Error initializing chat session."
                return

            response = chat.send_message_stream(prompt)
            full_response = ""
            
            for chunk in response:
                chunk_text = self._extract_response_text(chunk)
                if chunk_text and chunk_text != "I received an empty or blocked response from Gemini.":
                    full_response += chunk_text
                    yield chunk_text
                    
            if save_to_memory:
                self.memory.add_message("model", full_response)

        except Exception as e:
            logger.error(f"Gemini streaming generation error: {e}")
            yield f"\n[Error: {str(e)}]"
