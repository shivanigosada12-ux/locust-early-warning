import pandas as pd
import glob
import os

files = glob.glob("Weather_Data/**/*.csv", recursive=True)
files += glob.glob("Weather_Data/**/*.xlsx", recursive=True)

for file in files:
    if file.endswith(".xlsx"):
        df = pd.read_excel(file, header=3)
    else:
        df = pd.read_csv(file, skiprows=2)

    # Skip short forecast files
    if len(df) < 100:
        print("\nSkipping forecast:", os.path.basename(file))
        continue

    print("\n" + "=" * 50)
    print("FILE:", os.path.basename(file))

    df["time"] = pd.to_datetime(df["time"], errors="coerce")

    print("Total records:", len(df))
    print("Start date:", df["time"].min())
    print("End date:", df["time"].max())
    print("Missing dates:", df["time"].isna().sum())
    print("Duplicate dates:", df["time"].duplicated().sum())

    print("\nMissing values:")
    print(df.isnull().sum())

print("\nHistorical weather check completed!")