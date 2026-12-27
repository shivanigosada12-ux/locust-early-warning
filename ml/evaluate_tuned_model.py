
import pandas as pd
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data" / "processed" / "Locust_Early_Warning_Dataset.csv"

df = pd.read_csv(DATA_PATH)

features = [
    "REGION", "STARTMONTH", "PPT", "TMAX", "SOILMOISTURE",
    "temp_mean", "temp_max", "temp_min", "precipitation",
    "wind_speed_max", "humidity", "soil_moisture", "season",
    "temp_mean_previous_month", "precipitation_previous_month",
    "wind_speed_max_previous_month", "humidity_previous_month",
    "soil_moisture_previous_month"
]

target = "TARGET_LOCUSTPRESENT"

# Chronological split
train_df = df[df["TARGET_YEAR"] <= 1992].copy()
test_df = df[df["TARGET_YEAR"] == 1993].copy()

X_train = train_df[features]
y_train = train_df[target].astype(int)

X_test = test_df[features]
y_test = test_df[target].astype(int)

categorical_features = ["REGION", "season"]

numeric_features = [
    col for col in features
    if col not in categorical_features
]

preprocessor = ColumnTransformer([
    ("categorical", Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ]), categorical_features),

    ("numeric", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]), numeric_features)
])

# Tuned Random Forest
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

# Train
model.fit(X_train, y_train)

# Predict
predictions = model.predict(X_test)

print("\nTUNED RANDOM FOREST - TIME-BASED EVALUATION")
print("=" * 55)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nAccuracy:", round(accuracy_score(y_test, predictions), 4))
print("Precision:", round(precision_score(y_test, predictions, zero_division=0), 4))
print("Recall:", round(recall_score(y_test, predictions, zero_division=0), 4))
print("F1 Score:", round(f1_score(y_test, predictions, zero_division=0), 4))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))
