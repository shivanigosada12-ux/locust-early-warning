
from pathlib import Path

import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from sklearn.metrics import (
    make_scorer,
    precision_score,
    recall_score,
    f1_score
)

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data" / "processed" / "Locust_Early_Warning_Dataset.csv"

MODEL_DIR = ROOT / "ml" / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

print("\nLOCUSTGUARD 5-FOLD CROSS-VALIDATION")
print("=" * 55)


# --------------------------------------------------
# 3. SELECT INPUT FEATURES
# --------------------------------------------------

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


# --------------------------------------------------
# 4. CLEAN DATA
# --------------------------------------------------

df = df.dropna(subset=features + [target]).copy()

X = df[features]

y = df[target].astype(int)

print("Total records:", len(df))
print("Positive cases:", int(y.sum()))
print("Negative cases:", int((y == 0).sum()))


# --------------------------------------------------
# 5. IDENTIFY FEATURE TYPES
# --------------------------------------------------

categorical_features = [
    "REGION",
    "season"
]

numeric_features = [
    column for column in features
    if column not in categorical_features
]


# --------------------------------------------------
# 6. PREPROCESSING
# --------------------------------------------------

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ]
)

numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("categorical", categorical_transformer, categorical_features),
        ("numeric", numeric_transformer, numeric_features)
    ]
)


# --------------------------------------------------
# 7. DEFINE ML MODELS
# --------------------------------------------------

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


# --------------------------------------------------
# 8. 5-FOLD STRATIFIED CROSS-VALIDATION
# --------------------------------------------------

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


# --------------------------------------------------
# 9. EVALUATION METRICS
# --------------------------------------------------

scoring = {

    "accuracy": "accuracy",

    "precision": make_scorer(
        precision_score,
        zero_division=0
    ),

    "recall": make_scorer(
        recall_score,
        zero_division=0
    ),

    "f1": make_scorer(
        f1_score,
        zero_division=0
    )

}


# --------------------------------------------------
# 10. TRAIN AND VALIDATE MODELS
# --------------------------------------------------

results = []

for name, classifier in models.items():

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", classifier)
        ]
    )

    scores = cross_validate(
        pipeline,
        X,
        y,
        cv=cv,
        scoring=scoring
    )

    accuracy = scores["test_accuracy"].mean()
    precision = scores["test_precision"].mean()
    recall = scores["test_recall"].mean()
    f1 = scores["test_f1"].mean()

    results.append({

        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1

    })

    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))


# --------------------------------------------------
# 11. DISPLAY MODEL COMPARISON
# --------------------------------------------------

results_df = pd.DataFrame(results)

print("\n\nFINAL CROSS-VALIDATION COMPARISON")
print("=" * 55)

print(results_df.to_string(index=False))


# --------------------------------------------------
# 12. SAVE RESULTS
# --------------------------------------------------

output_path = MODEL_DIR / "cross_validation_results.csv"

results_df.to_csv(
    output_path,
    index=False
)

print("\nCross-validation results saved successfully!")
print("File location:", output_path)

print("\nLOCUSTGUARD VALIDATION COMPLETED!")
