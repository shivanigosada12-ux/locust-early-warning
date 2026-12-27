
from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "ml" / "model.pkl"

# Load the saved model
_saved = joblib.load(MODEL_PATH)
model = _saved["model"]
features = _saved["features"]


def predict_locust_risk(region, year, month, ppt, tmax, soilmoisture):
    """
    Predict locust presence probability from supplied weather conditions.
    This is an experimental classifier, not a validated forecast.
    """

    input_data = pd.DataFrame([{
        "REGION": str(region),
        "STARTYEAR": int(year),
        "STARTMONTH": int(month),
        "PPT": float(ppt),
        "TMAX": float(tmax),
        "SOILMOISTURE": float(soilmoisture),
    }], columns=features)

    probability = float(model.predict_proba(input_data)[0][1])
    prediction = int(model.predict(input_data)[0])

    return {
        "region": region,
        "probability": round(probability * 100, 2),
        "prediction": prediction,
        "risk": "Locust presence predicted" if prediction == 1
                else "Locust presence not predicted",
    }
