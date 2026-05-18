import keyboard
from services.logger import logger

class MediaControl:
    @staticmethod
    def play_pause() -> str:
        try:
            keyboard.send("play/pause media")
            return "Toggled play/pause."
        except Exception as e:
            logger.error(f"Failed to play/pause media: {e}")
            return "I couldn't control the media."

    @staticmethod
    def next_track() -> str:
        try:
            keyboard.send("next track")
            return "Skipped to next track."
        except Exception as e:
            logger.error(f"Failed to skip track: {e}")
            return "I couldn't skip the track."

    @staticmethod
    def prev_track() -> str:
        try:
            keyboard.send("previous track")
            return "Going back to previous track."
        except Exception as e:
            logger.error(f"Failed to go to previous track: {e}")
            return "I couldn't go back."

    @staticmethod
    def volume_up() -> str:
        try:
            # Send it a few times to make a noticeable difference
            for _ in range(5):
                keyboard.send("volume up")
            return "Turned volume up."
        except Exception as e:
            logger.error(f"Failed to turn volume up: {e}")
            return "I couldn't adjust the volume."

    @staticmethod
    def volume_down() -> str:
        try:
            for _ in range(5):
                keyboard.send("volume down")
            return "Turned volume down."
        except Exception as e:
            logger.error(f"Failed to turn volume down: {e}")
            return "I couldn't adjust the volume."
