"""Centralized configuration for LocustGuard."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
NDVI_DATA_DIR = PROCESSED_DATA_DIR / "ndvi"
BOUNDARY_DIR = DATA_DIR / "boundaries"
MODEL_DIR = BASE_DIR / "ml" / "models"
STATIC_DIR = BASE_DIR / "static"

GUJARAT_WEATHER_FILE = PROCESSED_DATA_DIR / "Gujarat_Weather_ML_Ready.csv"
RAJASTHAN_WEATHER_FILE = PROCESSED_DATA_DIR / "Rajasthan_Weather_ML_Ready.csv"
NDVI_FILE = NDVI_DATA_DIR / "ndvi_2019_2023.csv"
NDVI_MAPPED_FILE = NDVI_DATA_DIR / "ndvi_2019_2023_mapped.csv"
LOCUST_DATASET_FILE = PROCESSED_DATA_DIR / "Locust_Early_Warning_Dataset.csv"
TUNED_MODEL_PATH = MODEL_DIR / "tuned_random_forest.pkl"

OPEN_METEO_API_URL = "https://api.open-meteo.com/v1/forecast"
TIMEZONE = "Asia/Kolkata"

SUPPORTED_REGIONS = ["Gujarat", "Rajasthan"]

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

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "locustguard-development-secret-key",
)
DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
