
import pandas as pd
from pathlib import Path

folder = Path("data/raw/ndvi")
output_folder = Path("data/processed/ndvi")

output_folder.mkdir(parents=True, exist_ok=True)

files = list(folder.rglob("*.csv"))

all_data = []

for file in files:
    df = pd.read_csv(file)

    selected = df[
        ["ADM1_NAME", "ADM2_NAME", "year", "month", "mean"]
    ].copy()

    all_data.append(selected)

combined = pd.concat(all_data, ignore_index=True)

combined = combined.rename(columns={
    "ADM1_NAME": "state",
    "ADM2_NAME": "district",
    "mean": "ndvi"
})

combined = combined.sort_values(
    ["state", "district", "year", "month"]
)

output_file = output_folder / "ndvi_2019_2023.csv"

combined.to_csv(output_file, index=False)

print("NDVI DATASET PREPARED")
print("Shape:", combined.shape)
print("Missing NDVI values:", combined["ndvi"].isnull().sum())
print("Saved to:", output_file)
print("\nFirst five rows:")
print(combined.head())
