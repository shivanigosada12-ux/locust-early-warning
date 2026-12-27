
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from services.prediction_services import predict_locust_risk

result = predict_locust_risk(
    region="Rajasthan",
    year=2020,
    month=7,
    ppt=29.6,
    tmax=40.5,
    soilmoisture=0.0,
)

print("LOCUSTGUARD TEST PREDICTION")
print("--------------------------")
print(result)
