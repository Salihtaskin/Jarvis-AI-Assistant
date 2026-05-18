import logging
import os
from datetime import datetime
from config.settings import LOG_DIR

def setup_logger():
    """Configures and returns the main application logger."""
    logger = logging.getLogger("Jarvis")
    logger.setLevel(logging.DEBUG)

    # Prevent adding handlers multiple times
    if logger.hasHandlers():
        return logger

    # Log format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(message)s'
    )

    # File Handler
    log_filename = f"jarvis_{datetime.now().strftime('%Y-%m-%d')}.log"
    file_handler = logging.FileHandler(
        os.path.join(LOG_DIR, log_filename),
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

# Create a singleton instance to be imported
logger = setup_logger()
