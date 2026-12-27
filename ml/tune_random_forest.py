
import pandas as pd
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold

ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data" / "processed" / "Locust_Early_Warning_Dataset.csv"

df = pd.read_csv(DATA_PATH)

# Use records up to 1992 for training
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

# Identify feature types
categorical_features = ["REGION", "season"]

numeric_features = [
    col for col in features
    if col not in categorical_features
]

# Preprocessing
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

# Random Forest pipeline
pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        class_weight="balanced",
        random_state=42
    ))
])

# Hyperparameter combinations
parameters = {
    "classifier__n_estimators": [100, 300, 500],
    "classifier__max_depth": [3, 5, 10, None],
    "classifier__min_samples_leaf": [1, 2, 3, 5]
}

# Three-fold cross-validation
cv = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

# Tune primarily for F1-score
grid_search = GridSearchCV(
    estimator=pipeline,
    param_grid=parameters,
    scoring="f1",
    cv=cv,
    n_jobs=-1,
    verbose=1
)

print("\nSTARTING RANDOM FOREST TUNING")
print("=" * 50)

grid_search.fit(X, y)

print("\nBEST PARAMETERS")
print(grid_search.best_params_)

print("\nBEST CROSS-VALIDATION F1 SCORE")
print(round(grid_search.best_score_, 4))

# Save results
results_df = pd.DataFrame(grid_search.cv_results_)

results_df = results_df.sort_values(
    by="mean_test_score",
    ascending=False
)

output_path = ROOT / "ml" / "models" / "random_forest_tuning_results.csv"

results_df.to_csv(output_path, index=False)

print("\nTop 10 configurations:")
print(
    results_df[
        ["params", "mean_test_score", "std_test_score"]
    ].head(10).to_string(index=False)
)

print("\nResults saved to:", output_path)
