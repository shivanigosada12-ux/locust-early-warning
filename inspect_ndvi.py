
import pandas as pd
from pathlib import Path

ndvi_folder = Path("data/raw/ndvi")

files = list(ndvi_folder.rglob("*.csv"))

print("TOTAL NDVI FILES:", len(files))

for file in files:

    print("\n" + "=" * 60)
    print("FILE:", file.name)

    df = pd.read_csv(file)

    print("\nShape:", df.shape)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:", df.duplicated().sum())

    if "mean" in df.columns:
        print("\nNDVI statistics:")
        print(df["mean"].describe())

    if "ADM1_NAME" in df.columns:
        print("\nStates:")
        print(df["ADM1_NAME"].value_counts())

    if "ADM2_NAME" in df.columns:
        print("\nNumber of districts:")
        print(df["ADM2_NAME"].nunique())

print("\nNDVI INSPECTION COMPLETED")
