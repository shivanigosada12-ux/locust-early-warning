
import pandas as pd
from pathlib import Path

# Load original dataset
df = pd.read_csv("data/raw/India_Locust_ML.csv")

print("Original dataset size:", len(df))

# Remove exact duplicate rows
clean_df = df.drop_duplicates().copy()

print("Dataset size after deduplication:", len(clean_df))
print("Removed duplicate copies:", len(df) - len(clean_df))

# Create processed folder if it does not exist
Path("data/processed").mkdir(parents=True, exist_ok=True)

# Save processed dataset
clean_df.to_csv(
    "data/processed/India_Locust_ML_cleaned.csv",
    index=False
)

# Display label distribution
print("\nLABEL DISTRIBUTION AFTER DEDUPLICATION")

print(clean_df["LOCUSTPRESENT"].value_counts())

print("\nLABEL PERCENTAGES")

print(
    clean_df["LOCUSTPRESENT"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("\nProcessed dataset saved successfully.")
