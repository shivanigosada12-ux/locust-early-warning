
import pandas as pd


# ==========================================
# PREPARE NEXT 3 DAYS WEATHER FORECAST DATA
# ==========================================

def prepare_forecast_data(weather_data, days=3):

    daily = weather_data.get("daily", {})
    hourly = weather_data.get("hourly", {})

    # Prepare daily weather information
    forecast_df = pd.DataFrame({
        "date": daily.get("time", []),

        "temp_max": daily.get(
            "temperature_2m_max", []
        ),

        "temp_min": daily.get(
            "temperature_2m_min", []
        ),

        "precipitation": daily.get(
            "precipitation_sum", []
        ),

        "wind_speed_max": daily.get(
            "wind_speed_10m_max", []
        ),

        "soil_moisture": daily.get(
            "soil_moisture_0_to_7cm_mean", []
        )
    })

    if forecast_df.empty:
        raise ValueError("No daily forecast data available.")

    # Convert date into datetime format
    forecast_df["date"] = pd.to_datetime(
        forecast_df["date"]
    )

    # Ensure numeric types and handle missing soil moisture values
    for col in ["temp_max", "temp_min", "precipitation", "wind_speed_max", "soil_moisture"]:
        forecast_df[col] = pd.to_numeric(forecast_df[col], errors="coerce")

    forecast_df["soil_moisture"] = (
        forecast_df["soil_moisture"]
        .interpolate(limit_direction="both")
    )

    # Calculate approximate mean temperature
    forecast_df["temp_mean"] = (
        forecast_df["temp_max"] +
        forecast_df["temp_min"]
    ) / 2

    # ==========================================
    # PREPARE DAILY HUMIDITY
    # ==========================================

    humidity_df = pd.DataFrame({
        "time": hourly.get("time", []),

        "humidity": hourly.get(
            "relative_humidity_2m", []
        )
    })

    if not humidity_df.empty:

        humidity_df["date"] = pd.to_datetime(
            humidity_df["time"]
        ).dt.normalize()

        # Calculate average humidity for each day
        daily_humidity = (
            humidity_df.groupby("date")["humidity"]
            .mean()
            .reset_index()
        )

        # Merge humidity with daily forecast
        forecast_df = forecast_df.merge(
            daily_humidity,
            on="date",
            how="left"
        )

    else:
        forecast_df["humidity"] = None

    # Ensure numeric type and handle missing humidity values
    forecast_df["humidity"] = pd.to_numeric(
        forecast_df["humidity"],
        errors="coerce"
    ).interpolate(limit_direction="both")

    # ==========================================
    # SELECT NEXT N DAYS FROM CURRENT DATE
    # ==========================================

    today = pd.Timestamp.now(
        tz="Asia/Kolkata"
    ).tz_localize(None).normalize()

    forecast_df = forecast_df[
        forecast_df["date"] >= today
    ].head(int(days)).copy()

    if forecast_df.empty:
        raise ValueError(
            "Open-Meteo did not provide upcoming forecast days."
        )

    return forecast_df


# ==========================================
# CALCULATE ENVIRONMENTAL RISK SCORE
# ==========================================

def calculate_environmental_risk(forecast_df):

    forecast_df = forecast_df.copy()

    # Initialize risk score
    forecast_df["risk_score"] = 0

    # Temperature condition
    forecast_df.loc[
        forecast_df["temp_mean"].between(25, 35),
        "risk_score"
    ] += 25

    # Humidity condition
    forecast_df.loc[
        forecast_df["humidity"].between(40, 70),
        "risk_score"
    ] += 25

    # Soil moisture condition
    forecast_df.loc[
        forecast_df["soil_moisture"].between(0.10, 0.30),
        "risk_score"
    ] += 25

    # Wind speed condition
    forecast_df.loc[
        forecast_df["wind_speed_max"].between(5, 25),
        "risk_score"
    ] += 25

    # Classify environmental risk
    def classify_risk(score):

        if score >= 75:
            return "High"

        elif score >= 50:
            return "Moderate"

        else:
            return "Low"

    forecast_df["risk_level"] = (
        forecast_df["risk_score"].apply(classify_risk)
    )

    return forecast_df
