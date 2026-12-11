import pandas as pd
import glob
import os

files = glob.glob("Weather_Data/**/*.csv", recursive=True)

file_names = [
    "open-meteo-23.16N72.66E62m (2).csv",
    "open-meteo-23.16N72.66E62m (3).csv",
    "open-meteo-23.16N72.66E62m (4).csv"
]

dataframes = []

for name in file_names:
    path = next(f for f in files if os.path.basename(f) == name)
    df = pd.read_csv(path, skiprows=2)
    dataframes.append(df)

weather = pd.concat(dataframes, ignore_index=True)

weather["time"] = pd.to_datetime(weather["time"])

weather = weather.drop_duplicates(subset="time", keep="first")
weather = weather.sort_values("time").reset_index(drop=True)

weather.to_csv("Gujarat_Weather_Master.csv", index=False)

print("Gujarat weather merged successfully!")
print("Total records:", len(weather))
print("Start date:", weather["time"].min())
print("End date:", weather["time"].max())
print("Duplicate dates:", weather["time"].duplicated().sum())
print("Missing values:\n", weather.isnull().sum())