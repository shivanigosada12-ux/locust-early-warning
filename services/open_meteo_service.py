"""Open-Meteo weather service supporting live current, past 31-day rolling, and 16-day forecast data."""

import requests

API_URL = "https://api.open-meteo.com/v1/forecast"

LOCATIONS = {
    "Gujarat": {
        "latitude": 23.0225,
        "longitude": 72.5714,
        "city": "Ahmedabad",
    },
    "Rajasthan": {
        "latitude": 26.9124,
        "longitude": 75.7873,
        "city": "Jaipur",
    },
}


def get_weather_forecast(region: str, past_days: int = 0) -> dict:
    """Fetch current weather, 16-day forecast, and optionally past_days history."""
    if region not in LOCATIONS:
        raise ValueError("Invalid region selected. Choose Gujarat or Rajasthan.")

    location = LOCATIONS[region]
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "wind_speed_10m"
        ),
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "precipitation_probability_max,"
            "wind_speed_10m_max,"
            "soil_moisture_0_to_7cm_mean"
        ),
        "hourly": "relative_humidity_2m",
        "forecast_days": 16,
        "timezone": "Asia/Kolkata",
    }
    if past_days > 0:
        params["past_days"] = int(past_days)

    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    return {
        "region": region,
        "city": location["city"],
        "current": data.get("current", {}),
        "daily": data.get("daily", {}),
        "hourly": data.get("hourly", {}),
    }
