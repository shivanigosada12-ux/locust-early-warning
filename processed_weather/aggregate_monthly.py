import pandas as pd
import os

os.makedirs("Processed_Weather", exist_ok=True)

locations = ["Gujarat", "Rajasthan"]

for location in locations:

    input_file = f"Processed_Weather/{location}_Weather_Standardized.csv"

    df = pd.read_csv(input_file)

    df["date"] = pd.to_datetime(df["date"])

    # Monthly aggregation
    monthly = df.groupby(["year", "month"]).agg({
        "temp_mean": "mean",
        "temp_max": "max",
        "temp_min": "min",
        "precipitation": "sum",
        "wind_speed_max": "max",
        "humidity": "mean",
        "soil_moisture": "mean"
    }).reset_index()

    output_file = (
        f"Processed_Weather/{location}_Weather_Monthly.csv"
    )

    monthly.to_csv(output_file, index=False)

    print(f"\n{location} monthly aggregation completed!")
    print("Shape:", monthly.shape)
    print("Missing values:", monthly.isnull().sum().sum())

print("\nMONTHLY WEATHER AGGREGATION COMPLETED!")