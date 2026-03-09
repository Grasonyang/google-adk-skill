"""
Weather & Time Agent — Single Agent Example
Demonstrates a basic ADK agent with two custom tools.
"""
import datetime
from zoneinfo import ZoneInfo

from google.adk.agents import Agent


# --- Tool Functions ---

def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Use this tool when the user asks about weather conditions,
    temperature, or forecasts for a city.

    Args:
        city (str): The name of the city for which to retrieve weather.

    Returns:
        dict: Contains 'status' and 'report' or 'error_message'.
    """
    # In production, call a real weather API here
    weather_data = {
        "new york": "sunny, 25°C (77°F)",
        "london": "cloudy, 15°C (59°F)",
        "tokyo": "rainy, 20°C (68°F)",
        "taipei": "partly cloudy, 30°C (86°F)",
    }

    city_lower = city.lower()
    if city_lower in weather_data:
        return {
            "status": "success",
            "report": f"The weather in {city} is {weather_data[city_lower]}.",
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather data for '{city}' is not available.",
        }


def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city.

    Use this tool when the user asks about the current time
    or timezone information for a city.

    Args:
        city (str): The name of the city.

    Returns:
        dict: Contains 'status' and 'report' or 'error_message'.
    """
    timezone_map = {
        "new york": "America/New_York",
        "london": "Europe/London",
        "tokyo": "Asia/Tokyo",
        "taipei": "Asia/Taipei",
    }

    city_lower = city.lower()
    if city_lower not in timezone_map:
        return {
            "status": "error",
            "error_message": f"Timezone information for '{city}' is not available.",
        }

    tz = ZoneInfo(timezone_map[city_lower])
    now = datetime.datetime.now(tz)
    return {
        "status": "success",
        "report": f"The current time in {city} is {now.strftime('%Y-%m-%d %H:%M:%S %Z')}",
    }


# --- Agent Definition ---

root_agent = Agent(
    name="weather_time_agent",
    model="gemini-2.0-flash",
    description="Agent to answer questions about the time and weather in a city.",
    instruction=(
        "You are a helpful agent who can answer user questions about the "
        "time and weather in a city. Use the get_weather tool for weather "
        "queries and get_current_time for time queries. If the user asks "
        "about a city not in our database, let them know politely."
    ),
    tools=[get_weather, get_current_time],
)
