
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
    f1_score
)

ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data" / "processed" / "Locust_Early_Warning_Dataset.csv"

df = pd.read_csv(DATA_PATH)

target = "TARGET_LOCUSTPRESENT"

# Original features
all_features = [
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

# Features without REGION
features_without_region = [
    feature for feature in all_features
    if feature != "REGION"
]

# Chronological split
train_df = df[df["TARGET_YEAR"] <= 1992].copy()
test_df = df[df["TARGET_YEAR"] == 1993].copy()

y_train = train_df[target].astype(int)
y_test = test_df[target].astype(int)

experiments = {
    "With REGION": all_features,
    "Without REGION": features_without_region
}

results = []

for experiment_name, features in experiments.items():

    categorical_features = [
        col for col in ["REGION", "season"]
        if col in features
    ]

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

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(
            n_estimators=300,
            class_weight="balanced",
            min_samples_leaf=3,
            random_state=42
        ))
    ])

    model.fit(train_df[features], y_train)

    predictions = model.predict(test_df[features])

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(y_test, predictions, zero_division=0)
    recall = recall_score(y_test, predictions, zero_division=0)
    f1 = f1_score(y_test, predictions, zero_division=0)

    results.append({
        "Experiment": experiment_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    })

    print("\n", experiment_name)
    print("-" * 40)
    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))

# Save results
results_df = pd.DataFrame(results)

output_path = ROOT / "ml" / "models" / "region_experiment_results.csv"

results_df.to_csv(output_path, index=False)

print("\nFINAL COMPARISON")
print(results_df.to_string(index=False))

print("\nResults saved to:", output_path)

