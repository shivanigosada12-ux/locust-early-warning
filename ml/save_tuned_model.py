
from pathlib import Path
import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier


# PROJECT PATHS

ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data" / "processed" / "Locust_Early_Warning_Dataset.csv"

MODEL_DIR = ROOT / "ml" / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "tuned_random_forest.pkl"


# LOAD DATASET

df = pd.read_csv(DATA_PATH)

TARGET = "TARGET_LOCUSTPRESENT"

X = df.drop(columns=[TARGET])
y = df[TARGET]


# IDENTIFY FEATURES

categorical_features = ["REGION", "season"]

numeric_features = [
    col for col in X.columns
    if col not in categorical_features
]


# PREPROCESSING

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features),
    ("categorical", categorical_pipeline, categorical_features)
])


# TUNED RANDOM FOREST

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        max_depth=3,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=42
    ))
])


# TRAIN FINAL DEPLOYMENT MODEL

model.fit(X, y)


# SAVE MODEL

joblib.dump({
    "model": model,
    "features": list(X.columns),
    "target": TARGET
}, MODEL_PATH)

print("Tuned Random Forest saved successfully!")
print("Model path:", MODEL_PATH)
print("Features:", len(X.columns))
