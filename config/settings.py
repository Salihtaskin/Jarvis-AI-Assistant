import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "jarvis_memory.db"
LOG_DIR = BASE_DIR / "logs"

# Ensure log directory exists
os.makedirs(LOG_DIR, exist_ok=True)

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# Model Settings
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# Assistant Settings
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "Jarvis")

# UI Settings
THEME_MODE = "dark"
THEME_COLOR = "blue"

def is_configured():
    return bool(GEMINI_API_KEY)
