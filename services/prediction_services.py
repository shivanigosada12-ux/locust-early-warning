"""
Future-capable dual-ensemble locust outbreak prediction service.

Works for ANY year (1985-2035+):
- Uses historical monthly weather for 1985-2020 when available.
- Uses regional monthly climatology baselines (1985-2020) for future projections
  beyond 2020 (or user-provided climate overrides for scenario testing).
- Combines TWO leak-free ensembles (zero year leakage):
  1. Regional Climate-Lag Ensemble (Gujarat & Rajasthan weather + lag + engineered features)
  2. GLAD42 Desert-Locust Belt Ensemble (9,720 consecutive region-months across 8 countries)
"""

import json
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "ml" / "models"

REGIONAL_MODEL_PATH = MODEL_DIR / "regional_ensemble.pkl"
BELT_MODEL_PATH = MODEL_DIR / "belt_ensemble.pkl"
CLIMATOLOGY_PATH = DATA_DIR / "monthly_climatology.json"
METRICS_PATH = MODEL_DIR / "model_metrics.json"

_regional_bundle = None
_belt_bundle = None
_climatology = None
_weather_datasets = None


def _ensure_loaded():
    global _regional_bundle, _belt_bundle, _climatology, _weather_datasets
    if _regional_bundle is None:
        _regional_bundle = joblib.load(REGIONAL_MODEL_PATH)
    if _belt_bundle is None:
        _belt_bundle = joblib.load(BELT_MODEL_PATH)
    if _climatology is None:
        with open(CLIMATOLOGY_PATH, "r", encoding="utf-8") as f:
            _climatology = json.load(f)
    if _weather_datasets is None:
        _weather_datasets = {
            "Gujarat": pd.read_csv(DATA_DIR / "Gujarat_Weather_ML_Ready.csv"),
            "Rajasthan": pd.read_csv(DATA_DIR / "Rajasthan_Weather_ML_Ready.csv"),
        }


def get_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Summer"
    if month in (6, 7, 8, 9):
        return "Monsoon"
    return "Post-Monsoon"


def get_model_metrics() -> dict:
    if METRICS_PATH.exists():
        with open(METRICS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def get_climatology_row(region: str, month: int) -> dict:
    _ensure_loaded()
    return dict(_climatology[region][str(month)])


def _classify_risk(probability_percent: float) -> str:
    if probability_percent < 30:
        return "Low Risk"
    if probability_percent < 60:
        return "Moderate Risk"
    return "High Risk"


def build_regional_row(region: str, month: int, w: dict) -> pd.DataFrame:
    _ensure_loaded()
    temp_mean = float(w["temp_mean"])
    temp_max = float(w["temp_max"])
    temp_min = float(w["temp_min"])
    precip = float(w["precipitation"])
    wind = float(w["wind_speed_max"])
    humidity = float(w["humidity"])
    sm = float(w["soil_moisture"])
    ppt = float(w.get("PPT", precip))
    tmax = float(w.get("TMAX", temp_max))
    glad_sm = float(w.get("SOILMOISTURE", sm))

    prev_temp = float(w["temp_mean_previous_month"])
    prev_precip = float(w["precipitation_previous_month"])
    prev_wind = float(w["wind_speed_max_previous_month"])
    prev_hum = float(w["humidity_previous_month"])
    prev_sm = float(w["soil_moisture_previous_month"])

    row = {
        "REGION": region,
        "STARTMONTH": month,
        "month_sin": float(np.sin(2 * np.pi * month / 12)),
        "month_cos": float(np.cos(2 * np.pi * month / 12)),
        "PPT": ppt,
        "log_ppt": float(np.log1p(max(ppt, 0.0))),
        "TMAX": tmax,
        "SOILMOISTURE": glad_sm,
        "temp_mean": temp_mean,
        "temp_max": temp_max,
        "temp_min": temp_min,
        "temp_range": temp_max - temp_min,
        "precipitation": precip,
        "log_precip": float(np.log1p(max(precip, 0.0))),
        "wind_speed_max": wind,
        "humidity": humidity,
        "soil_moisture": sm,
        "season": w.get("season") or get_season(month),
        "temp_mean_previous_month": prev_temp,
        "precipitation_previous_month": prev_precip,
        "wind_speed_max_previous_month": prev_wind,
        "humidity_previous_month": prev_hum,
        "soil_moisture_previous_month": prev_sm,
        "rain_delta": precip - prev_precip,
        "sm_delta": sm - prev_sm,
        "temp_delta": temp_mean - prev_temp,
        "humidity_delta": humidity - prev_hum,
        "aridity_proxy": temp_mean / (humidity + 1.0),
    }
    return pd.DataFrame([row], columns=_regional_bundle["features"])


def build_belt_row(month: int, w: dict) -> pd.DataFrame:
    _ensure_loaded()
    ppt = float(w.get("PPT", w["precipitation"]))
    tmax = float(w.get("TMAX", w["temp_max"]))
    sm = float(w.get("SOILMOISTURE", w["soil_moisture"]))
    ppt_prev = float(w.get("PPT_prev", w["precipitation_previous_month"]))
    tmax_prev = float(w.get("TMAX_prev", w["temp_mean_previous_month"]))
    sm_prev = float(w.get("SOILMOISTURE_prev", w["soil_moisture_previous_month"]))

    row = {
        "STARTMONTH": month,
        "PPT": ppt,
        "TMAX": tmax,
        "SOILMOISTURE": sm,
        "PPT_prev": ppt_prev,
        "TMAX_prev": tmax_prev,
        "SOILMOISTURE_prev": sm_prev,
        "month_sin": float(np.sin(2 * np.pi * month / 12)),
        "month_cos": float(np.cos(2 * np.pi * month / 12)),
        "log_ppt": float(np.log1p(max(ppt, 0.0))),
        "log_ppt_prev": float(np.log1p(max(ppt_prev, 0.0))),
        "sm_x_temp": sm * tmax,
        "ppt_delta": ppt - ppt_prev,
        "sm_delta": sm - sm_prev,
    }
    return pd.DataFrame([row], columns=_belt_bundle["features"])


def score_dual_ensemble(region: str, month: int, w: dict) -> dict:
    """Run both leak-free ensembles and return blended & component probabilities."""
    _ensure_loaded()
    X_reg = build_regional_row(region, month, w)
    reg_model = _regional_bundle["model"]
    reg_classes = list(reg_model.classes_)
    reg_prob = float(reg_model.predict_proba(X_reg)[0][reg_classes.index(1)]) * 100.0

    X_belt = build_belt_row(month, w)
    belt_model = _belt_bundle["model"]
    belt_classes = list(belt_model.classes_)
    belt_prob = float(belt_model.predict_proba(X_belt)[0][belt_classes.index(1)]) * 100.0

    # Weighted blend: regional climate-lag model (60%) + global belt climate model (40%)
    blended = round(0.60 * reg_prob + 0.40 * belt_prob, 2)
    prediction = 1 if blended >= 50.0 else 0
    risk_level = _classify_risk(blended)

    return {
        "probability": blended,
        "regional_probability": round(reg_prob, 2),
        "belt_probability": round(belt_prob, 2),
        "prediction": prediction,
        "risk_level": risk_level,
        "risk": (
            "Locust outbreak risk detected — monitor field conditions"
            if prediction == 1
            else "Low outbreak likelihood under selected conditions"
        ),
    }


def predict_locust_risk(
    region: str,
    year: int,
    month: int,
    ppt: float | None = None,
    tmax: float | None = None,
    soilmoisture: float | None = None,
    humidity: float | None = None,
    wind_speed: float | None = None,
) -> dict:
    """
    Predict next-month locust outbreak risk for ANY year (1985-2035+).

    Uses actual historical weather for 1985-2020 and regional monthly climatology
    baselines for future projections (2021+), combined with any user climate overrides.
    """
    _ensure_loaded()

    if region not in _weather_datasets:
        raise ValueError("Select Gujarat or Rajasthan.")
    year = int(year)
    month = int(month)
    if not 1985 <= year <= 2035:
        raise ValueError("Year must be between 1985 and 2035.")
    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    target_year = year + (1 if month == 12 else 0)
    target_month = 1 if month == 12 else month + 1

    # Look up historical weather if available; otherwise use monthly climatology
    weather_df = _weather_datasets[region]
    hist_match = weather_df[(weather_df["year"] == year) & (weather_df["month"] == month)]

    if not hist_match.empty:
        row = hist_match.iloc[0]
        w = {
            "temp_mean": float(row["temp_mean"]),
            "temp_max": float(row["temp_max"]),
            "temp_min": float(row["temp_min"]),
            "precipitation": float(row["precipitation"]),
            "wind_speed_max": float(row["wind_speed_max"]),
            "humidity": float(row["humidity"]),
            "soil_moisture": float(row["soil_moisture"]),
            "season": str(row["season"]),
            "temp_mean_previous_month": float(row["temp_mean_previous_month"]),
            "precipitation_previous_month": float(row["precipitation_previous_month"]),
            "wind_speed_max_previous_month": float(row["wind_speed_max_previous_month"]),
            "humidity_previous_month": float(row["humidity_previous_month"]),
            "soil_moisture_previous_month": float(row["soil_moisture_previous_month"]),
            "PPT": float(row["precipitation"]),
            "TMAX": float(row["temp_max"]),
            "SOILMOISTURE": float(row["soil_moisture"]),
        }
        data_source = "Historical Weather (1985–2020)"
    else:
        w = get_climatology_row(region, month)
        data_source = "Future Projection (Monthly Climatology Baseline)"

    # Apply any user-provided scenario overrides
    custom_used = False
    if ppt is not None:
        w["PPT"] = float(ppt)
        w["precipitation"] = float(ppt)
        custom_used = True
    if tmax is not None:
        w["TMAX"] = float(tmax)
        w["temp_max"] = float(tmax)
        w["temp_mean"] = round((float(tmax) + float(w["temp_min"])) / 2.0, 2)
        custom_used = True
    if soilmoisture is not None:
        w["SOILMOISTURE"] = float(soilmoisture)
        w["soil_moisture"] = float(soilmoisture)
        custom_used = True
    if humidity is not None:
        w["humidity"] = float(humidity)
        custom_used = True
    if wind_speed is not None:
        w["wind_speed_max"] = float(wind_speed)
        custom_used = True

    if custom_used and hist_match.empty:
        data_source = "Future Projection (Climatology + Custom Scenario)"

    scored = score_dual_ensemble(region, month, w)

    return {
        "region": region,
        "year": year,
        "month": month,
        "target_year": target_year,
        "target_month": target_month,
        "data_source": data_source,
        "inputs": {
            "temp_max": round(float(w["temp_max"]), 1),
            "temp_mean": round(float(w["temp_mean"]), 1),
            "precipitation": round(float(w["precipitation"]), 1),
            "humidity": round(float(w["humidity"]), 1),
            "wind_speed_max": round(float(w["wind_speed_max"]), 1),
            "soil_moisture": round(float(w["soil_moisture"]), 3),
        },
        **scored,
    }


def predict_future_outlook(
    region: str,
    start_year: int | None = None,
    start_month: int | None = None,
    months: int = 12,
) -> list[dict]:
    """Generate a rolling 12-month future outbreak risk outlook for any region."""
    _ensure_loaded()
    if region not in _weather_datasets:
        raise ValueError("Invalid region. Choose Gujarat or Rajasthan.")

    now = datetime.now()
    y = int(start_year) if start_year is not None else now.year
    m = int(start_month) if start_month is not None else now.month

    month_names = [
        "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    results = []
    for _ in range(max(1, min(months, 24))):
        # Source month predicts the FOLLOWING target month
        src_m = 12 if m == 1 else m - 1
        src_y = y - 1 if m == 1 else y

        w = get_climatology_row(region, src_m)
        scored = score_dual_ensemble(region, src_m, w)
        results.append({
            "year": y,
            "month": m,
            "label": f"{month_names[m]} {y}",
            "date": f"{y}-{m:02d}",
            "season": get_season(m),
            "temp_mean": round(float(w["temp_mean"]), 1),
            "precipitation": round(float(w["precipitation"]), 1),
            "humidity": round(float(w["humidity"]), 1),
            "soil_moisture": round(float(w["soil_moisture"]), 3),
            "source_period": f"{src_y}-{src_m:02d}",
            **scored,
        })
        m += 1
        if m > 12:
            m = 1
            y += 1

    return results
