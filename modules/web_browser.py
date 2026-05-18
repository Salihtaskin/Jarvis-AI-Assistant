import webbrowser
import urllib.parse
from services.logger import logger

class WebBrowser:
    @staticmethod
    def search_google(query: str) -> str:
        """Opens a Google search for the query."""
        try:
            encoded_query = urllib.parse.quote_plus(query)
            url = f"https://www.google.com/search?q={encoded_query}"
            webbrowser.open(url)
            return f"I have opened a Google search for: {query}"
        except Exception as e:
            logger.error(f"Failed to search Google: {e}")
            return "I was unable to open the web browser."

    @staticmethod
    def open_url(url: str) -> str:
        """Opens a specific URL."""
        try:
            if not url.startswith("http://") and not url.startswith("https://"):
                url = "https://" + url
            webbrowser.open(url)
            return f"Opening {url}..."
        except Exception as e:
            logger.error(f"Failed to open URL {url}: {e}")
            return "I was unable to open that website."
