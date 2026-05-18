import threading
from core.gemini_client import GeminiClient
from core.ai_router import AIRouter
from services.voice_service import VoiceService
from services.logger import logger

# Import Modules
from modules.system_info import SystemInfo
from modules.weather import WeatherService
from modules.web_browser import WebBrowser
from modules.app_launcher import AppLauncher
from modules.media_control import MediaControl

class AssistantEngine:
    def __init__(self, ui_callback_func):
        """
        Initializes the main assistant engine.
        ui_callback_func: A function to call to update the UI with a new message.
                          Signature: func(role: str, text: str, is_final: bool)
        """
        self.ui_callback = ui_callback_func
        self.gemini = GeminiClient()
        self.router = AIRouter()
        self.voice = VoiceService()
        
        self.weather_service = WeatherService()

    def process_input(self, text: str):
        """Processes text input from the user."""
        if not text.strip():
            return

        # 1. Update UI with user message
        self.ui_callback("user", text, is_final=True)

        # Run processing in a background thread to prevent UI freezing
        threading.Thread(target=self._process_async, args=(text,), daemon=True).start()

    def _process_async(self, text: str):
        try:
            # 2. Route the command
            route_data = self.router.route_command(text)
            intent = route_data.get("intent", "chat")
            params = route_data.get("parameters", {})

            # 3. Execute Module based on intent
            if intent == "weather":
                city = params.get("city")
                if city:
                    result = self.weather_service.get_weather(city)
                    self._respond(result)
                else:
                    self._chat_fallback(text)
                    
            elif intent == "web_search":
                query = params.get("query")
                if query:
                    result = WebBrowser.search_google(query)
                    self._respond(result)
                else:
                    self._chat_fallback(text)
                    
            elif intent == "app_launch":
                app_name = params.get("app_name")
                if app_name:
                    if app_name.lower() in ["downloads", "documents", "home"]:
                        result = AppLauncher.open_folder(app_name)
                    else:
                        result = AppLauncher.open_application(app_name)
                    self._respond(result)
                else:
                    self._chat_fallback(text)
                    
            elif intent == "media_control":
                action = params.get("action")
                if action == "play_pause": result = MediaControl.play_pause()
                elif action == "next": result = MediaControl.next_track()
                elif action == "prev": result = MediaControl.prev_track()
                elif action == "vol_up": result = MediaControl.volume_up()
                elif action == "vol_down": result = MediaControl.volume_down()
                else: result = MediaControl.play_pause() # Default toggle
                self._respond(result)
                
            elif intent == "system_info":
                stats = SystemInfo.get_all_stats()
                # Feed stats to Gemini to formulate a nice response
                prompt = f"The user asked about system info. Here are the current stats:\n{stats}\nSummarize this nicely."
                self._chat_fallback(prompt, save_to_memory=False)
                
            else:
                # Default chat intent
                self._chat_fallback(text)

        except Exception as e:
            logger.error(f"Error in async processing: {e}")
            self._respond("I encountered an internal error processing that request.")

    def _respond(self, text: str):
        """Responds with text to the UI and optionally Voice."""
        self.gemini.memory.add_message("model", text) # Save action result to memory manually
        self.ui_callback("model", text, is_final=True)
        # We can trigger voice here if a setting was enabled.
        # self.voice.speak(text)

    def _chat_fallback(self, text: str, save_to_memory: bool = True):
        """Uses Gemini for standard conversation."""
        # Using stream for better UX
        self.ui_callback("model", "", is_final=False) # Prepare UI for stream
        
        full_text = ""
        for chunk in self.gemini.generate_response_stream(text, save_to_memory=save_to_memory):
            if chunk:
                full_text += chunk
                self.ui_callback("model", chunk, is_final=False)
                
        self.ui_callback("model", full_text, is_final=True)

    def listen_and_process(self):
        """Initiates voice listening and processes the result."""
        def _listen_thread():
            self.ui_callback("system", "Listening...", is_final=True)
            text = self.voice.listen()
            if text:
                self.process_input(text)
            else:
                self.ui_callback("system", "Listening finished. No speech detected.", is_final=True)
                
        threading.Thread(target=_listen_thread, daemon=True).start()
