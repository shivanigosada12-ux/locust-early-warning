
import pandas as pd
from pathlib import Path

folder = Path("data/raw/ndvi")
files = list(folder.rglob("*.csv"))

all_data = []

for file in files:
    df = pd.read_csv(file)

    all_data.append(
        df[[
            "ADM1_NAME",
            "ADM2_NAME",
            "year",
            "month",
            "mean",
            "image_count"
        ]]
    )

combined = pd.concat(all_data, ignore_index=True)

combined["ndvi_missing"] = combined["mean"].isnull()

print("IMAGE COUNT STATISTICS:")
print(combined["image_count"].describe())

print("\nIMAGE COUNT WHEN NDVI IS AVAILABLE:")
print(
    combined.loc[
        combined["ndvi_missing"] == False, "image_count"
    ].describe()
)

print("\nIMAGE COUNT WHEN NDVI IS MISSING:")
print(
    combined.loc[
        combined["ndvi_missing"] == True, "image_count"
    ].describe()
)

print("\nIMAGE COUNT BY NDVI STATUS:")
print(
    combined.groupby("ndvi_missing")["image_count"]
    .agg(["count", "min", "max", "mean"])
)

print("\nIMAGE COUNT INVESTIGATION COMPLETED")
