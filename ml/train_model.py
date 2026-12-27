
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    roc_auc_score,
)

# Project paths
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "processed" / "India_Locust_ML_cleaned.csv"
MODEL_PATH = ROOT / "ml" / "model.pkl"

# Load dataset
df = pd.read_csv(DATA_PATH)

features = [
    "REGION",
    "STARTYEAR",
    "STARTMONTH",
    "PPT",
    "TMAX",
    "SOILMOISTURE",
]

target = "LOCUSTPRESENT"

df = df.dropna(subset=features + [target]).copy()
df["REGION"] = df["REGION"].astype(str)
df[target] = df[target].astype(int)

# Chronological split: train on earlier years, test on later years
cutoff_year = 2018

train_df = df[df["STARTYEAR"] <= cutoff_year]
test_df = df[df["STARTYEAR"] > cutoff_year]

if train_df.empty or test_df.empty:
    raise ValueError("Not enough data for chronological train/test split.")

X_train = train_df[features]
y_train = train_df[target]

X_test = test_df[features]
y_test = test_df[target]

# Preprocess region as categorical; pass numeric features through
preprocessor = ColumnTransformer(
    transformers=[
        ("region", OneHotEncoder(handle_unknown="ignore"), ["REGION"]),
        (
            "numeric",
            "passthrough",
            ["STARTYEAR", "STARTMONTH", "PPT", "TMAX", "SOILMOISTURE"],
        ),
    ]
)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=300,
                class_weight="balanced",
                random_state=42,
                min_samples_leaf=3,
            ),
        ),
    ]
)

# Train
model.fit(X_train, y_train)

# Evaluate on later years
predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:, 1]

print("\nLOCUSTGUARD MODEL EVALUATION")
print("=" * 40)
print("Training records:", len(train_df))
print("Testing records:", len(test_df))
print("Training through year:", cutoff_year)
print("Testing years:", test_df["STARTYEAR"].min(), "-", test_df["STARTYEAR"].max())

print("\nAccuracy:", round(accuracy_score(y_test, predictions), 4))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("\nClassification Report:")
print(classification_report(y_test, predictions, zero_division=0))

if y_test.nunique() == 2:
    print("ROC-AUC:", round(roc_auc_score(y_test, probabilities), 4))
else:
    print("ROC-AUC unavailable: test set contains only one class.")

# Save trained pipeline
joblib.dump(
    {
        "model": model,
        "features": features,
        "target": target,
        "cutoff_year": cutoff_year,
    },
    MODEL_PATH,
)

print("\nSaved trained model to:", MODEL_PATH)