
import joblib
import pandas as pd
from pathlib import Path


# ==========================================
# LOAD EXISTING RANDOM FOREST MODEL
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    ROOT / "ml" / "models" / "tuned_random_forest.pkl"
)

saved_model = joblib.load(MODEL_PATH)

model = saved_model["model"]
features = saved_model["features"]


# ==========================================
# SEASON IDENTIFICATION
# ==========================================

def get_season(month):

    if month in [12, 1, 2]:
        return "Winter"

    elif month in [3, 4, 5]:
        return "Summer"

    elif month in [6, 7, 8, 9]:
        return "Monsoon"

    else:
        return "Post-Monsoon"


# ==========================================
# FUTURE ML PREDICTION
# ==========================================

def predict_future_locust_risk(region, forecast_df):

    if region not in ["Gujarat", "Rajasthan"]:
        raise ValueError("Invalid region.")

    results = []

    for _, row in forecast_df.iterrows():

        forecast_date = pd.Timestamp(row["date"])

        # Previous calendar month
        source_date = forecast_date - pd.DateOffset(months=1)

        input_values = {

            "REGION": region,

            "STARTYEAR": source_date.year,

            "STARTMONTH": source_date.month,

            "PPT": row["precipitation"],

            "TMAX": row["temp_max"],

            "SOILMOISTURE": row["soil_moisture"],

            "temp_mean": row["temp_mean"],

            "temp_max": row["temp_max"],

            "temp_min": row["temp_min"],

            "precipitation": row["precipitation"],

            "wind_speed_max": row["wind_speed_max"],

            "humidity": row["humidity"],

            "soil_moisture": row["soil_moisture"],

            "season": get_season(source_date.month),

            # Previous-month features are unavailable
            # in the current daily forecast.
            # The trained pipeline will impute them.
            "temp_mean_previous_month": None,

            "precipitation_previous_month": None,

            "wind_speed_max_previous_month": None,

            "humidity_previous_month": None,

            "soil_moisture_previous_month": None,

            "TARGET_YEAR": forecast_date.year,

            "TARGET_MONTH": forecast_date.month
        }

        input_df = pd.DataFrame(
            [input_values],
            columns=features
        )

        probabilities = model.predict_proba(input_df)[0]

        positive_index = list(model.classes_).index(1)

        probability = float(
            probabilities[positive_index]
        ) * 100

        prediction = int(
            model.predict(input_df)[0]
        )

        if probability < 30:
            risk_level = "Low"

        elif probability < 60:
            risk_level = "Moderate"

        else:
            risk_level = "High"

        results.append({

            "date": forecast_date.strftime("%Y-%m-%d"),

            "locust_probability": round(probability, 2),

            "prediction": prediction,

            "locust_status": (
                "Locust presence predicted"
                if prediction == 1
                else "Locust presence not predicted"
            ),

            "risk_level": risk_level

        })

    return results
