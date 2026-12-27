
from pathlib import Path
import joblib
import pandas as pd


# PROJECT PATHS

ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "ml" / "models" / "tuned_random_forest.pkl"

DATA_DIR = ROOT / "data" / "processed"


# LOAD TUNED RANDOM FOREST MODEL

_saved = joblib.load(MODEL_PATH)

model = _saved["model"]
features = _saved["features"]

print("Tuned Random Forest model loaded successfully!")
print("Expected features:", len(features))


# LOAD HISTORICAL WEATHER DATA

weather_datasets = {
    "Gujarat": pd.read_csv(
        DATA_DIR / "Gujarat_Weather_ML_Ready.csv"
    ),

    "Rajasthan": pd.read_csv(
        DATA_DIR / "Rajasthan_Weather_ML_Ready.csv"
    )
}


def predict_locust_risk(region, year, month, ppt, tmax, soilmoisture):
    """
    Predict next-month locust presence probability.

    Uses user-provided GLAD42 environmental inputs
    and corresponding historical monthly weather data.

    This is an experimental classifier, not a validated forecast.
    """

    # VALIDATE INPUTS

    if region not in weather_datasets:
        raise ValueError("Select Gujarat or Rajasthan.")

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    # CALCULATE NEXT MONTH

    target_year = year
    target_month = month + 1

    if target_month > 12:
        target_month = 1
        target_year += 1

    # GET WEATHER DATASET FOR SELECTED REGION

    weather_df = weather_datasets[region]

    # FIND WEATHER RECORD FOR SELECTED YEAR AND MONTH

    weather_row = weather_df[
        (weather_df["year"] == year) &
        (weather_df["month"] == month)
    ]

    if weather_row.empty:
        raise ValueError(
            f"No historical weather data available for "
            f"{region}, {year}-{month:02d}."
        )

    weather_row = weather_row.iloc[0]

    # PREPARE ALL 21 MODEL FEATURES

    input_values = {
        "REGION": region,
        "STARTYEAR": year,
        "STARTMONTH": month,
        "PPT": float(ppt),
        "TMAX": float(tmax),
        "SOILMOISTURE": float(soilmoisture),

        "temp_mean": weather_row["temp_mean"],
        "temp_max": weather_row["temp_max"],
        "temp_min": weather_row["temp_min"],
        "precipitation": weather_row["precipitation"],
        "wind_speed_max": weather_row["wind_speed_max"],
        "humidity": weather_row["humidity"],
        "soil_moisture": weather_row["soil_moisture"],
        "season": weather_row["season"],

        "temp_mean_previous_month":
            weather_row["temp_mean_previous_month"],

        "precipitation_previous_month":
            weather_row["precipitation_previous_month"],

        "wind_speed_max_previous_month":
            weather_row["wind_speed_max_previous_month"],

        "humidity_previous_month":
            weather_row["humidity_previous_month"],

        "soil_moisture_previous_month":
            weather_row["soil_moisture_previous_month"],

        "TARGET_YEAR": target_year,
        "TARGET_MONTH": target_month
    }

    # CREATE INPUT DATAFRAME IN TRAINING FEATURE ORDER

    input_data = pd.DataFrame(
        [input_values],
        columns=features
    )

    # PREDICT LOCUST PROBABILITY

    probabilities = model.predict_proba(input_data)[0]

    positive_class_index = list(model.classes_).index(1)

    probability = float(
        probabilities[positive_class_index]
    )

    prediction = int(model.predict(input_data)[0])

    probability_percent = round(probability * 100, 2)

    # CLASSIFY RISK

    if probability_percent < 30:
        risk_level = "Low Risk"

    elif probability_percent < 60:
        risk_level = "Moderate Risk"

    else:
        risk_level = "High Risk"

    # RETURN RESULTS

    return {
        "region": region,
        "year": year,
        "month": month,
        "target_year": target_year,
        "target_month": target_month,
        "probability": probability_percent,
        "prediction": prediction,
        "risk_level": risk_level,

        "risk": (
            "Locust presence predicted"
            if prediction == 1
            else "Locust presence not predicted"
        )
    }
