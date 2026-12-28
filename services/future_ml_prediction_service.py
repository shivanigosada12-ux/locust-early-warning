"""
Live rolling future ML prediction service using the dual-ensemble models.

Combines Open-Meteo past 31-day history + 16-day forecast (when reachable)
with regional monthly climatology baselines so previous-month lag features
and monthly precipitation equivalents match the training distribution.
"""

import pandas as pd

from services.prediction_services import (
    get_climatology_row,
    get_season,
    score_dual_ensemble,
)


def _compute_past_30d_baseline(weather_data: dict, region: str, ref_date: pd.Timestamp) -> dict:
    """Compute real previous-30-day rolling weather from Open-Meteo history, or climatology."""
    prev_month = (ref_date - pd.DateOffset(months=1)).month
    clim = get_climatology_row(region, prev_month)

    daily = weather_data.get("daily", {}) if weather_data else {}
    dates = daily.get("time", [])
    if not dates:
        return clim

    df = pd.DataFrame({
        "date": pd.to_datetime(dates),
        "temp_max": pd.to_numeric(daily.get("temperature_2m_max", []), errors="coerce"),
        "temp_min": pd.to_numeric(daily.get("temperature_2m_min", []), errors="coerce"),
        "precipitation": pd.to_numeric(daily.get("precipitation_sum", []), errors="coerce"),
        "wind_speed_max": pd.to_numeric(daily.get("wind_speed_10m_max", []), errors="coerce"),
        "soil_moisture": pd.to_numeric(daily.get("soil_moisture_0_to_7cm_mean", []), errors="coerce"),
    })
    df["temp_mean"] = (df["temp_max"] + df["temp_min"]) / 2.0

    past = df[(df["date"] < ref_date) & (df["date"] >= ref_date - pd.Timedelta(days=30))]
    if len(past) < 7:
        return clim

    scale = 30.0 / len(past)
    result = dict(clim)
    if past["temp_mean"].notna().any():
        result["temp_mean_previous_month"] = float(past["temp_mean"].mean())
    if past["precipitation"].notna().any():
        result["precipitation_previous_month"] = float(past["precipitation"].sum() * scale)
    if past["wind_speed_max"].notna().any():
        result["wind_speed_max_previous_month"] = float(past["wind_speed_max"].mean())
    if past["soil_moisture"].notna().any():
        result["soil_moisture_previous_month"] = float(past["soil_moisture"].mean())

    hourly = weather_data.get("hourly", {})
    if hourly.get("time"):
        hdf = pd.DataFrame({
            "date": pd.to_datetime(hourly["time"]),
            "humidity": pd.to_numeric(hourly.get("relative_humidity_2m", []), errors="coerce"),
        })
        hp = hdf[(hdf["date"] < ref_date) & (hdf["date"] >= ref_date - pd.Timedelta(days=30))]
        if hp["humidity"].notna().any():
            result["humidity_previous_month"] = float(hp["humidity"].mean())

    return result


def predict_future_locust_risk(
    region: str,
    forecast_df: pd.DataFrame,
    weather_data: dict | None = None,
) -> list[dict]:
    if region not in ("Gujarat", "Rajasthan"):
        raise ValueError("Invalid region.")

    results = []
    for _, row in forecast_df.iterrows():
        forecast_date = pd.Timestamp(row["date"])
        clim = get_climatology_row(region, forecast_date.month)
        past_stats = _compute_past_30d_baseline(weather_data, region, forecast_date)

        # Scale daily precipitation to a 30-day equivalent blended with recent trend
        daily_rain = 0.0 if pd.isna(row["precipitation"]) else float(row["precipitation"])
        est_monthly_rain = max(daily_rain * 30.0 * 0.35 + clim["precipitation"] * 0.65, daily_rain)

        temp_max = clim["temp_max"] if pd.isna(row["temp_max"]) else float(row["temp_max"])
        temp_min = clim["temp_min"] if pd.isna(row["temp_min"]) else float(row["temp_min"])
        temp_mean = (temp_max + temp_min) / 2.0
        wind = clim["wind_speed_max"] if pd.isna(row["wind_speed_max"]) else float(row["wind_speed_max"])
        humidity = clim["humidity"] if pd.isna(row["humidity"]) else float(row["humidity"])
        sm = clim["soil_moisture"] if pd.isna(row["soil_moisture"]) else float(row["soil_moisture"])

        features_dict = {
            "temp_mean": temp_mean,
            "temp_max": temp_max,
            "temp_min": temp_min,
            "precipitation": est_monthly_rain,
            "wind_speed_max": wind,
            "humidity": humidity,
            "soil_moisture": sm,
            "season": get_season(forecast_date.month),
            "temp_mean_previous_month": past_stats["temp_mean_previous_month"],
            "precipitation_previous_month": past_stats["precipitation_previous_month"],
            "wind_speed_max_previous_month": past_stats["wind_speed_max_previous_month"],
            "humidity_previous_month": past_stats["humidity_previous_month"],
            "soil_moisture_previous_month": past_stats["soil_moisture_previous_month"],
            "PPT": est_monthly_rain,
            "TMAX": temp_max,
            "SOILMOISTURE": sm,
        }

        scored = score_dual_ensemble(region, forecast_date.month, features_dict)
        results.append({
            "date": forecast_date.strftime("%Y-%m-%d"),
            "locust_probability": scored["probability"],
            "regional_probability": scored["regional_probability"],
            "belt_probability": scored["belt_probability"],
            "prediction": scored["prediction"],
            "locust_status": (
                "Outbreak risk predicted"
                if scored["prediction"] == 1
                else "Low outbreak likelihood"
            ),
            "risk_level": scored["risk_level"].replace(" Risk", ""),
        })

    return results
