import os
import sys
import customtkinter as ctk
from config.settings import THEME_MODE, THEME_COLOR, is_configured
from ui.app_window import AppWindow
from services.logger import logger

def main():
    logger.info("Starting Jarvis AI Assistant...")

    # Configure CustomTkinter
    ctk.set_appearance_mode(THEME_MODE)
    ctk.set_default_color_theme(THEME_COLOR)

    if not is_configured():
        logger.warning("Configuration missing! API Keys are not set.")

    try:
        app = AppWindow()
        app.mainloop()
    except Exception as e:
        logger.error(f"Critical Application Error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
