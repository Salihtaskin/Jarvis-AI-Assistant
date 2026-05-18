import requests
from config.settings import WEATHER_API_KEY
from services.logger import logger

class WeatherService:
    def __init__(self):
        self.api_key = WEATHER_API_KEY
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"

    def get_weather(self, city: str) -> str:
        if not self.api_key or self.api_key == "your_openweathermap_api_key_here":
            return "Weather API key is not configured. Please add it to the .env file."
        
        response = None
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric" # Use metric by default
            }
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            temp = data['main']['temp']
            feels_like = data['main']['feels_like']
            desc = data['weather'][0]['description']
            humidity = data['main']['humidity']
            wind_speed = data['wind']['speed']
            
            return (f"The current weather in {city.title()} is {desc} with a temperature "
                    f"of {temp}°C (feels like {feels_like}°C). "
                    f"Humidity is {humidity}% and wind speed is {wind_speed} m/s.")
            
        except requests.exceptions.HTTPError as e:
            if response and response.status_code == 404:
                return f"Sorry, I couldn't find the weather for '{city}'. Please check the city name."
            elif response and response.status_code == 401:
                return "Invalid Weather API key. Please check your configuration."
            logger.error(f"HTTP error fetching weather: {e}")
            return "There was a network error while fetching the weather."
        except Exception as e:
            logger.error(f"Error fetching weather for {city}: {e}")
            return "I encountered an error while trying to fetch the weather."
