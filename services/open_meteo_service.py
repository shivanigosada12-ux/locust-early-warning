
import requests


# ==========================================
# OPEN-METEO API CONFIGURATION
# ==========================================

API_URL = "https://api.open-meteo.com/v1/forecast"


# Representative city coordinates

LOCATIONS = {

    "Gujarat": {
        "latitude": 23.0225,
        "longitude": 72.5714,
        "city": "Ahmedabad"
    },

    "Rajasthan": {
        "latitude": 26.9124,
        "longitude": 75.7873,
        "city": "Jaipur"
    }
}


# ==========================================
# GET CURRENT WEATHER AND FORECAST
# ==========================================

def get_weather_forecast(region):

    if region not in LOCATIONS:
        raise ValueError("Invalid region selected.")

    location = LOCATIONS[region]

    params = {

        "latitude": location["latitude"],
        "longitude": location["longitude"],

        # CURRENT WEATHER

        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "wind_speed_10m"
        ),

        # DAILY WEATHER FORECAST

        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "precipitation_probability_max,"
            "wind_speed_10m_max,"
            "soil_moisture_0_to_7cm_mean"
        ),

        # HOURLY WEATHER DATA

        "hourly": (
            "relative_humidity_2m"
        ),

        # FORECAST SETTINGS

        "forecast_days": 16,

        "timezone": "Asia/Kolkata"
    }

    # SEND API REQUEST

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    weather_data = response.json()

    # RETURN WEATHER DATA

    return {

        "region": region,

        "city": location["city"],

        "current": weather_data.get("current", {}),

        "daily": weather_data.get("daily", {}),

        "hourly": weather_data.get("hourly", {})

    }
