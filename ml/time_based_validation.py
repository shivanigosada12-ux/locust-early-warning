
from pathlib import Path

import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# Project paths
ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data" / "processed" / "Locust_Early_Warning_Dataset.csv"

MODEL_DIR = ROOT / "ml" / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

# Input features
features = [
    "REGION",
    "STARTMONTH",
    "PPT",
    "TMAX",
    "SOILMOISTURE",
    "temp_mean",
    "temp_max",
    "temp_min",
    "precipitation",
    "wind_speed_max",
    "humidity",
    "soil_moisture",
    "season",
    "temp_mean_previous_month",
    "precipitation_previous_month",
    "wind_speed_max_previous_month",
    "humidity_previous_month",
    "soil_moisture_previous_month"
]

target = "TARGET_LOCUSTPRESENT"

# Remove missing values
df = df.dropna(subset=features + [target]).copy()

# Chronological split
train_df = df[df["TARGET_YEAR"] <= 1992].copy()
test_df = df[df["TARGET_YEAR"] == 1993].copy()

X_train = train_df[features]
y_train = train_df[target].astype(int)

X_test = test_df[features]
y_test = test_df[target].astype(int)

print("\nLOCUSTGUARD TIME-BASED VALIDATION")
print("=" * 55)

print("Training records:", len(train_df))
print("Testing records:", len(test_df))

print("\nTraining target distribution:")
print(y_train.value_counts().sort_index())

print("\nTesting target distribution:")
print(y_test.value_counts().sort_index())

# Feature types
categorical_features = ["REGION", "season"]

numeric_features = [
    col for col in features
    if col not in categorical_features
]

# Preprocessing
categorical_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

numeric_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

preprocessor = ColumnTransformer([
    ("categorical", categorical_transformer, categorical_features),
    ("numeric", numeric_transformer, numeric_features)
])

# Models
models = {
    "Logistic Regression": LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        min_samples_leaf=3,
        random_state=42
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=2,
        random_state=42
    )
}

results = []

# Train and evaluate
for name, classifier in models.items():

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, zero_division=0
    )
    recall = recall_score(
        y_test, predictions, zero_division=0
    )
    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    })

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification Report:")
    print(classification_report(
        y_test, predictions, zero_division=0
    ))

# Save comparison
results_df = pd.DataFrame(results)

output_path = MODEL_DIR / "time_based_validation_results.csv"

results_df.to_csv(output_path, index=False)

print("\nTIME-BASED MODEL COMPARISON")
print("=" * 55)
print(results_df.to_string(index=False))

print("\nResults saved to:", output_path)
