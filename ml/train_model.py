
from pathlib import Path

import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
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
    "soil_moisture_previous_month",
]

target = "TARGET_LOCUSTPRESENT"

# Remove rows with missing target or features
df = df.dropna(subset=features + [target]).copy()

df[target] = df[target].astype(int)

# Separate inputs and target
X = df[features]
y = df[target]

# Identify categorical and numerical columns
categorical_features = ["REGION", "season"]

numeric_features = [
    column for column in features
    if column not in categorical_features
]

# Preprocessing for categorical data
categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ]
)

# Preprocessing for numerical data
numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)

# Combine preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("categorical", categorical_transformer, categorical_features),
        ("numeric", numeric_transformer, numeric_features),
    ]
)

# Split dataset into training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

# Define models
models = {
    "Logistic Regression": LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42,
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        min_samples_leaf=3,
        random_state=42,
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=2,
        random_state=42,
    ),
}

results = []

print("\nLOCUSTGUARD MODEL TRAINING")
print("=" * 50)

print("Total records:", len(df))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# Train and evaluate each model
for name, classifier in models.items():

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", classifier),
        ]
    )

    # Train model
    model.fit(X_train, y_train)

    # Predictions
    predictions = model.predict(X_test)

    # Evaluation
    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(y_test, predictions, zero_division=0)
    recall = recall_score(y_test, predictions, zero_division=0)
    f1 = f1_score(y_test, predictions, zero_division=0)

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
    })

    print("\n" + "=" * 50)
    print(name)
    print("=" * 50)

    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))

    # Save trained model
    model_path = MODEL_DIR / (name.lower().replace(" ", "_") + ".pkl")

    joblib.dump(
        {
            "model": model,
            "features": features,
            "target": target,
        },
        model_path,
    )

    print("Saved model:", model_path)

# Display comparison
results_df = pd.DataFrame(results)

print("\n\nMODEL COMPARISON")
print("=" * 50)
print(results_df.to_string(index=False))

# Save comparison results
results_df.to_csv(MODEL_DIR / "model_comparison.csv", index=False)

print("\nModel training completed successfully!")
