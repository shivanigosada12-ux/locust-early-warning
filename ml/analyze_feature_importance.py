
import joblib
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "ml" / "models" / "random_forest.pkl"

# Load saved model dictionary
saved_data = joblib.load(MODEL_PATH)

# Extract actual pipeline
model = saved_data["model"]

# Get preprocessing and classifier steps
preprocessor = model.named_steps["preprocessor"]
classifier = model.named_steps["classifier"]

# Get feature names after preprocessing
feature_names = preprocessor.get_feature_names_out()

# Get feature importance scores
importance = classifier.feature_importances_

# Create comparison table
importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance
})

# Sort from highest to lowest
importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

print("\nRANDOM FOREST FEATURE IMPORTANCE")
print("=" * 50)

print(importance_df.to_string(index=False))

# Save results
output_path = ROOT / "ml" / "models" / "feature_importance.csv"

importance_df.to_csv(output_path, index=False)

print("\nSaved to:", output_path)
