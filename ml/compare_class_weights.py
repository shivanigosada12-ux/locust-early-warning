
import pandas as pd
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import make_scorer, recall_score, f1_score, precision_score

ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data" / "processed" / "Locust_Early_Warning_Dataset.csv"

df = pd.read_csv(DATA_PATH)

# Use only earlier years for this experiment.
# Keep 1993 as a separate chronological test set.
train_df = df[df["TARGET_YEAR"] <= 1992].copy()

features = [
    "REGION", "STARTMONTH", "PPT", "TMAX", "SOILMOISTURE",
    "temp_mean", "temp_max", "temp_min", "precipitation",
    "wind_speed_max", "humidity", "soil_moisture", "season",
    "temp_mean_previous_month", "precipitation_previous_month",
    "wind_speed_max_previous_month", "humidity_previous_month",
    "soil_moisture_previous_month"
]

target = "TARGET_LOCUSTPRESENT"

X = train_df[features]
y = train_df[target].astype(int)

categorical_features = ["REGION", "season"]
numeric_features = [
    col for col in features if col not in categorical_features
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

class_weights = {
    "Balanced": "balanced",
    "Balanced Subsample": "balanced_subsample",
    "No Class Weight": None
}

cv = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

scoring = {
    "accuracy": "accuracy",
    "precision": make_scorer(precision_score, zero_division=0),
    "recall": make_scorer(recall_score, zero_division=0),
    "f1": make_scorer(f1_score, zero_division=0)
}

results = []

for name, weight in class_weights.items():

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(
            n_estimators=300,
            class_weight=weight,
            min_samples_leaf=3,
            random_state=42
        ))
    ])

    scores = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=scoring
    )

    results.append({
        "Class Weight": name,
        "Accuracy": scores["test_accuracy"].mean(),
        "Precision": scores["test_precision"].mean(),
        "Recall": scores["test_recall"].mean(),
        "F1 Score": scores["test_f1"].mean()
    })

results_df = pd.DataFrame(results)

print("\nCLASS WEIGHT COMPARISON")
print("=" * 55)
print(results_df.to_string(index=False))

output_path = ROOT / "ml" / "models" / "class_weight_results.csv"
results_df.to_csv(output_path, index=False)

print("\nResults saved to:", output_path)
