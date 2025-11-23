"""
Weather Service for fetching weather data from OpenWeatherMap API
"""
import requests
from typing import Dict, List, Optional
from datetime import datetime


class WeatherService:
    """Service to interact with OpenWeatherMap API for weather data"""

    def __init__(self, api_key: str, latitude: float, longitude: float):
        """
        Initialize the Weather Service

        Args:
            api_key: OpenWeatherMap API key
            latitude: Latitude of the location (Ottawa: 45.4215)
            longitude: Longitude of the location (Ottawa: -75.6972)
        """
        self.api_key = api_key
        self.latitude = latitude
        self.longitude = longitude
        self.base_url = "https://api.openweathermap.org/data/2.5"

    def get_current_weather(self) -> Dict:
        """
        Get current weather conditions

        Returns:
            Dictionary containing current weather data
        """
        url = f"{self.base_url}/weather"
        params = {
            "lat": self.latitude,
            "lon": self.longitude,
            "appid": self.api_key,
            "units": "metric"
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching current weather: {e}")
            return {}

    def get_forecast(self) -> Dict:
        """
        Get 5-day weather forecast (3-hour intervals)

        Returns:
            Dictionary containing forecast data
        """
        url = f"{self.base_url}/forecast"
        params = {
            "lat": self.latitude,
            "lon": self.longitude,
            "appid": self.api_key,
            "units": "metric"
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching forecast: {e}")
            return {}

    def extract_snow_data(self, weather_data: Dict) -> Dict:
        """
        Extract snow-related information from weather data

        Args:
            weather_data: Raw weather data from API

        Returns:
            Dictionary with snow information
        """
        snow_info = {
            "snow_1h": 0,
            "snow_3h": 0,
            "is_snowing": False,
            "temperature": None,
            "conditions": "",
            "timestamp": None
        }

        if not weather_data:
            return snow_info

        # Extract snow accumulation
        if "snow" in weather_data:
            snow_info["snow_1h"] = weather_data["snow"].get("1h", 0)
            snow_info["snow_3h"] = weather_data["snow"].get("3h", 0)

        # Check if currently snowing
        if "weather" in weather_data:
            for condition in weather_data["weather"]:
                if "snow" in condition.get("main", "").lower() or \
                   "snow" in condition.get("description", "").lower():
                    snow_info["is_snowing"] = True
                    snow_info["conditions"] = condition.get("description", "")

        # Get temperature
        if "main" in weather_data:
            snow_info["temperature"] = weather_data["main"].get("temp")

        # Get timestamp
        if "dt" in weather_data:
            snow_info["timestamp"] = datetime.fromtimestamp(weather_data["dt"])

        return snow_info

    def get_snow_forecast(self, hours: int = 24) -> List[Dict]:
        """
        Get snow forecast for the next specified hours

        Args:
            hours: Number of hours to forecast (default: 24)

        Returns:
            List of dictionaries containing snow forecast data
        """
        forecast_data = self.get_forecast()
        snow_forecasts = []

        if not forecast_data or "list" not in forecast_data:
            return snow_forecasts

        now = datetime.now()

        for item in forecast_data["list"]:
            forecast_time = datetime.fromtimestamp(item["dt"])
            time_diff = (forecast_time - now).total_seconds() / 3600

            if time_diff > hours:
                break

            snow_data = self.extract_snow_data(item)
            if snow_data["is_snowing"] or snow_data["snow_3h"] > 0:
                snow_forecasts.append(snow_data)

        return snow_forecasts
