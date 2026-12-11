import pandas as pd
import glob
import os

files = glob.glob("Weather_Data/**/*.csv", recursive=True)

file1 = next(f for f in files if os.path.basename(f) == "open-meteo-23.16N72.66E62m (2).csv")
file2 = next(f for f in files if os.path.basename(f) == "open-meteo-23.16N72.66E62m (3).csv")

df1 = pd.read_csv(file1, skiprows=2)
df2 = pd.read_csv(file2, skiprows=2)

df1["time"] = pd.to_datetime(df1["time"])
df2["time"] = pd.to_datetime(df2["time"])

overlap1 = df1[df1["time"].dt.year == 1990].sort_values("time").reset_index(drop=True)
overlap2 = df2[df2["time"].dt.year == 1990].sort_values("time").reset_index(drop=True)

print("1990 records in first file:", len(overlap1))
print("1990 records in second file:", len(overlap2))

if overlap1.equals(overlap2):
    print("RESULT: Both 1990 datasets match exactly.")
else:
    print("RESULT: Differences found in 1990 data.")

    comparison = overlap1.compare(overlap2)
    print(comparison.head(20))