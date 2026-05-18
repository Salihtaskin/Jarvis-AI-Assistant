import threading
from services.logger import logger

from typing import Any

# Graceful optional imports
try:
    import speech_recognition as sr
    HAS_SR = True
except ImportError:
    sr: Any = None
    HAS_SR = False
    logger.warning("speech_recognition module not found. Voice input disabled.")

try:
    import pyttsx3
    HAS_TTS = True
except ImportError:
    pyttsx3: Any = None
    HAS_TTS = False
    logger.warning("pyttsx3 module not found. Text-to-speech disabled.")


class VoiceService:
    def __init__(self):
        self.is_listening = False
        self.is_speaking = False
        self.recognizer = None
        self.microphone = None
        self.tts_engine = None

        if HAS_SR and sr is not None:
            self.recognizer = sr.Recognizer()
            try:
                self.microphone = sr.Microphone()
            except Exception as e:
                logger.warning(f"No default microphone found. Voice input disabled. {e}")
                self.microphone = None

            if self.microphone:
                try:
                    with self.microphone as source:
                        self.recognizer.adjust_for_ambient_noise(source, duration=1)
                except Exception as e:
                    logger.warning(f"Could not adjust for ambient noise. {e}")

        if HAS_TTS and pyttsx3 is not None:
            try:
                self.tts_engine = pyttsx3.init()
                voices = self.tts_engine.getProperty('voices')
                for voice in voices:
                    if "Zira" in voice.name or "female" in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
                self.tts_engine.setProperty('rate', 170)
            except Exception as e:
                logger.error(f"Failed to initialize TTS: {e}")
                self.tts_engine = None

    def speak(self, text: str, callback=None):
        """Speaks the given text using pyttsx3 in a separate thread to prevent blocking."""
        if not HAS_TTS or not self.tts_engine:
            logger.warning("TTS is disabled or not available. Cannot speak.")
            if callback: callback()
            return

        def _speak_thread():
            self.is_speaking = True
            try:
                if self.tts_engine is not None:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
            except Exception as e:
                logger.error(f"TTS Error: {e}")
            finally:
                self.is_speaking = False
                if callback:
                    callback()

        threading.Thread(target=_speak_thread, daemon=True).start()

    def listen(self, timeout=5) -> str:
        """Listens for a single command and returns the transcribed text."""
        if not HAS_SR or self.microphone is None or self.recognizer is None:
            logger.error("Speech recognition is disabled or no microphone is available.")
            return ""

        self.is_listening = True
        try:
            with self.microphone as source:
                logger.info("Listening...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            logger.info("Processing speech...")
            if sr is not None:
                text = self.recognizer.recognize_google(audio)
                return text
            return ""
        except Exception as e:
            # General catch-all to satisfy type checker without exposing internal SR exceptions that might be None
            if sr is not None and isinstance(e, sr.WaitTimeoutError):
                logger.debug("Listening timed out.")
            elif sr is not None and isinstance(e, sr.UnknownValueError):
                logger.debug("Could not understand audio.")
            elif sr is not None and isinstance(e, sr.RequestError):
                logger.error(f"Could not request results from SR service; {e}")
            else:
                logger.error(f"Microphone error: {e}")
            return ""
        finally:
            self.is_listening = False
