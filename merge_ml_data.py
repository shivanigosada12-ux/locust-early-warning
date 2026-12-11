import pandas as pd
import os

# Load monthly locust data
locust = pd.read_csv(
    "data/processed/Locust_Monthly_Gujarat_Rajasthan.csv"
)

# Load historical weather data
gujarat = pd.read_csv(
    "data/processed/Gujarat_Weather_ML_Ready.csv"
)

rajasthan = pd.read_csv(
    "data/processed/Rajasthan_Weather_ML_Ready.csv"
)

# Add state names
gujarat["REGION"] = "Gujarat"
rajasthan["REGION"] = "Rajasthan"

# Combine weather datasets
weather = pd.concat(
    [gujarat, rajasthan],
    ignore_index=True
)

# Rename date columns for merging
weather = weather.rename(columns={
    "year": "STARTYEAR",
    "month": "STARTMONTH"
})

# Merge locust labels with historical weather
merged = pd.merge(
    locust,
    weather,
    on=["REGION", "STARTYEAR", "STARTMONTH"],
    how="inner",
    suffixes=("_locust", "_weather")
)

# Save merged dataset
os.makedirs("data/processed", exist_ok=True)

output_file = "data/processed/Locust_Weather_ML_Dataset.csv"

merged.to_csv(output_file, index=False)

# Display results
print("LOCUST + WEATHER MERGE COMPLETED!")
print("Dataset shape:", merged.shape)

print("\nRecords by region:")
print(merged["REGION"].value_counts())

print("\nLocust distribution:")
print(merged["LOCUSTPRESENT"].value_counts())

print("\nMissing values:")
print(merged.isnull().sum())

print("\nSaved to:", output_file)