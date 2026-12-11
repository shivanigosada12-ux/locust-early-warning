import pandas as pd

for state in ["Gujarat", "Rajasthan"]:

    file_path = f"processed_weather/{state}_Weather_Validated.csv"

    df = pd.read_csv(file_path)

    def get_season(month):
        if month in [12, 1, 2]:
            return "Winter"
        elif month in [3, 4, 5]:
            return "Summer"
        elif month in [6, 7, 8, 9]:
            return "Monsoon"
        else:
            return "Post-Monsoon"

    df["season"] = df["month"].apply(get_season)

    output_path = f"processed_weather/{state}_Weather_Features.csv"

    df.to_csv(output_path, index=False)

    print(state, "completed:", df.shape)
    print(df[["year", "month", "season"]].head())