import sqlite3
import json
from datetime import datetime
from config.settings import DB_PATH
from services.logger import logger

class MemoryService:
    def __init__(self):
        self.db_path = DB_PATH
        self._init_db()

    def _init_db(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS chat_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        role TEXT NOT NULL,
                        content TEXT NOT NULL,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS user_preferences (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    )
                ''')
                conn.commit()
            logger.info("Database initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")

    def add_message(self, role: str, content: str):
        """Adds a message to the chat history."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('INSERT INTO chat_history (role, content) VALUES (?, ?)', (role, content))
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to add message to memory: {e}")

    def get_recent_history(self, limit: int = 20) -> list:
        """Retrieves recent conversation history formatted for Gemini."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT role, content FROM chat_history ORDER BY id DESC LIMIT ?', (limit,))
                rows = cursor.fetchall()
                # Return in chronological order
                return [{'role': r[0], 'parts': [r[1]]} for r in reversed(rows)]
        except Exception as e:
            logger.error(f"Failed to fetch history: {e}")
            return []

    def clear_history(self):
        """Clears the conversation history."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM chat_history')
                conn.commit()
            logger.info("Chat history cleared.")
        except Exception as e:
            logger.error(f"Failed to clear history: {e}")
