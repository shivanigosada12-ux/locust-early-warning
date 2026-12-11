import pandas as pd
import glob
import os

files = glob.glob("Cleaned_NDVI/*2023*_cleaned.csv")

dataframes = []

for file in files:
    df = pd.read_csv(file)
    dataframes.append(df)
    print("Loaded:", os.path.basename(file), "Records:", len(df))

combined = pd.concat(dataframes, ignore_index=True)

combined = combined.sort_values(
    ["ADM1_NAME", "ADM2_NAME", "year", "month"]
)

combined.to_csv(
    "NDVI_2023_Master.csv",
    index=False
)

print("\nMaster dataset created!")
print("Total records:", len(combined))
print("Columns:", len(combined.columns))
print("Saved as: NDVI_2023_Master.csv")