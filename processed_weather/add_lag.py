import pandas as pd

features = [
    "temp_mean",
    "precipitation",
    "wind_speed_max",
    "humidity",
    "soil_moisture"
]

for state in ["Gujarat", "Rajasthan"]:

    file_path = f"processed_weather/{state}_Weather_Features.csv"
    df = pd.read_csv(file_path)

    df = df.sort_values(["year", "month"]).reset_index(drop=True)

    for feature in features:
        df[f"{feature}_previous_month"] = df[feature].shift(1)

    output_path = f"processed_weather/{state}_Weather_ML_Ready.csv"

    df.to_csv(output_path, index=False)

    print(state, "completed:", df.shape)
    print(df.head(3).to_string(index=False))