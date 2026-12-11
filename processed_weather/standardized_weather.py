import pandas as pd
import os

# Create output folder if it doesn't exist
os.makedirs("Processed_Weather", exist_ok=True)

# Column names to standardize
rename_columns = {
    "time": "date",
    "temperature_2m_mean (°C)": "temp_mean",
    "temperature_2m_max (°C)": "temp_max",
    "temperature_2m_min (°C)": "temp_min",
    "precipitation_sum (mm)": "precipitation",
    "wind_speed_10m_max (km/h)": "wind_speed_max",
    "relative_humidity_2m_mean (%)": "humidity",
    "winddirection_10m_dominant (°)": "wind_direction",
    "soil_moisture_0_to_7cm_mean (m³/m³)": "soil_moisture"
}

# Process both locations
locations = ["Gujarat", "Rajasthan"]

for location in locations:

    input_file = f"{location}_Weather_Master.csv"

    df = pd.read_csv(input_file)

    # Rename columns
    df = df.rename(columns=rename_columns)

    # Convert date
    df["date"] = pd.to_datetime(df["date"])

    # Extract year and month
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    # Save standardized dataset
    output_file = f"Processed_Weather/{location}_Weather_Standardized.csv"

    df.to_csv(output_file, index=False)

    print(f"\n{location} standardized successfully!")
    print("Shape:", df.shape)
    print("Missing values:", df.isnull().sum().sum())
    print("Columns:", df.columns.tolist())

print("\nWEATHER STANDARDIZATION COMPLETED!")