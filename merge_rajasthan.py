import pandas as pd
import glob
import os

# --------------------------------
# 1. Find Rajasthan weather files
# --------------------------------

csv_files = glob.glob("Weather_Data/**/*.csv", recursive=True)
excel_files = glob.glob("Weather_Data/**/*.xlsx", recursive=True)

# --------------------------------
# 2. Read 1985–2005 CSV file
# --------------------------------

csv_path = next(
    f for f in csv_files
    if os.path.basename(f) == "open-meteo-27.10N75.78E460m (1).csv"
)

df1 = pd.read_csv(csv_path, skiprows=2)

# --------------------------------
# 3. Read 2006–2020 Excel file
# --------------------------------

excel_path = next(
    f for f in excel_files
    if os.path.basename(f) == "open-meteo-27.10N75.78E460m (2).xlsx"
)

df2 = pd.read_excel(excel_path, header=3)

# --------------------------------
# 4. Clean column names
# --------------------------------

df1.columns = df1.columns.str.replace("Â", "", regex=False)
df2.columns = df2.columns.str.replace("Â", "", regex=False)

# --------------------------------
# 5. Keep common weather features
# --------------------------------

common_columns = [
    "time",
    "temperature_2m_mean (°C)",
    "temperature_2m_max (°C)",
    "temperature_2m_min (°C)",
    "precipitation_sum (mm)",
    "wind_speed_10m_max (km/h)",
    "relative_humidity_2m_mean (%)",
    "winddirection_10m_dominant (°)",
    "soil_moisture_0_to_7cm_mean (m³/m³)"
]

df1 = df1[common_columns]
df2 = df2[common_columns]

# --------------------------------
# 6. Combine datasets
# --------------------------------

weather = pd.concat([df1, df2], ignore_index=True)

# --------------------------------
# 7. Clean dates and sort
# --------------------------------

weather["time"] = pd.to_datetime(
    weather["time"], errors="coerce"
)

weather = weather.dropna(subset=["time"])

weather = weather.sort_values("time").reset_index(drop=True)

# --------------------------------
# 8. Remove duplicate dates
# --------------------------------

weather = weather.drop_duplicates(
    subset="time",
    keep="first"
)

# --------------------------------
# 9. Save final dataset
# --------------------------------

weather.to_csv(
    "Rajasthan_Weather_Master.csv",
    index=False
)

# --------------------------------
# 10. Validation report
# --------------------------------

print("\nRAJASTHAN WEATHER CLEANING COMPLETED!")

print("\nTotal records:", len(weather))
print("Start date:", weather["time"].min())
print("End date:", weather["time"].max())
print("Duplicate dates:", weather["time"].duplicated().sum())

print("\nMissing values:")
print(weather.isnull().sum())

print("\nFinal dataset shape:")
print(weather.shape)

print("\nColumn names:")
print(weather.columns.tolist())