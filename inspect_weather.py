import pandas as pd
import glob
import os

files = glob.glob("Weather_Data/**/*.csv", recursive=True)
files += glob.glob("Weather_Data/**/*.xlsx", recursive=True)

print("Total files found:", len(files))

for file in files:
    print("\n" + "=" * 50)
    print("FILE:", os.path.basename(file))

    try:
        if file.endswith(".xlsx"):
            df = pd.read_excel(file)
        else:
            df = pd.read_csv(file, skiprows=2)

        print("Shape:", df.shape)
        print("Columns:", list(df.columns))
        print("\nFirst 5 rows:")
        print(df.head())

    except Exception as e:
        print("Could not read file:", e)

print("\nInspection completed!")