#!/usr/bin/env python3
"""
Snow Shovel Agent - Recommends when to shovel snow in Ottawa based on weather data
"""
import os
import sys
from dotenv import load_dotenv
from weather_service import WeatherService
from snow_analyzer import SnowAnalyzer


class SnowShovelAgent:
    """Main agent that coordinates weather fetching and snow analysis"""

    def __init__(self, api_key: str, latitude: float, longitude: float):
        """
        Initialize the Snow Shovel Agent

        Args:
            api_key: OpenWeatherMap API key
            latitude: Latitude of location
            longitude: Longitude of location
        """
        self.weather_service = WeatherService(api_key, latitude, longitude)
        self.snow_analyzer = SnowAnalyzer()

    def run(self, forecast_hours: int = 24) -> None:
        """
        Run the agent to get snow shoveling recommendation

        Args:
            forecast_hours: Number of hours to look ahead in forecast (default: 24)
        """
        print("Fetching weather data for Ottawa, Ontario...")
        print()

        # Get current weather
        current_weather = self.weather_service.get_current_weather()
        if not current_weather:
            print("Error: Could not fetch current weather data.")
            print("Please check your API key and internet connection.")
            return

        # Extract snow data from current weather
        current_snow_data = self.weather_service.extract_snow_data(current_weather)

        # Get snow forecast
        forecast_data = self.weather_service.get_snow_forecast(hours=forecast_hours)

        # Generate recommendation
        recommendation = self.snow_analyzer.generate_recommendation(
            current_snow_data,
            forecast_data
        )

        # Display recommendation
        formatted_output = self.snow_analyzer.format_recommendation(recommendation)
        print(formatted_output)

        # Additional details if there's forecasted snow
        if forecast_data:
            print("\nDETAILED FORECAST:")
            print("-" * 60)
            for item in forecast_data[:8]:  # Show next 8 periods
                timestamp = item.get("timestamp")
                snow_3h = item.get("snow_3h", 0)
                temp = item.get("temperature")
                conditions = item.get("conditions", "Snow")

                if timestamp:
                    print(f"{timestamp.strftime('%Y-%m-%d %H:%M')} | "
                          f"{snow_3h:.1f}mm | {temp:.1f}°C | {conditions}")


def main():
    """Main entry point for the Snow Shovel Agent"""
    # Load environment variables
    load_dotenv()

    # Get configuration from environment
    api_key = os.getenv("OPENWEATHER_API_KEY")
    latitude = float(os.getenv("LATITUDE", 45.4215))
    longitude = float(os.getenv("LONGITUDE", -75.6972))

    # Validate API key
    if not api_key or api_key == "your_api_key_here":
        print("Error: OPENWEATHER_API_KEY not set!")
        print()
        print("Please follow these steps:")
        print("1. Get a free API key from: https://openweathermap.org/api")
        print("2. Copy .env.example to .env")
        print("3. Replace 'your_api_key_here' with your actual API key")
        print()
        sys.exit(1)

    # Create and run agent
    agent = SnowShovelAgent(api_key, latitude, longitude)
    agent.run(forecast_hours=24)


if __name__ == "__main__":
    main()
