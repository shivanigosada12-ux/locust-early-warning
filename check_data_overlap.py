import pandas as pd

locust = pd.read_csv(
    "data/processed/Locust_Monthly_Gujarat_Rajasthan.csv"
)

for state in ["Gujarat", "Rajasthan"]:

    weather_file = f"data/processed/{state}_Weather_ML_Ready.csv"
    weather = pd.read_csv(weather_file)

    state_locust = locust[locust["REGION"] == state]

    locust_dates = set(
        zip(state_locust["STARTYEAR"], state_locust["STARTMONTH"])
    )

    weather_dates = set(
        zip(weather["year"], weather["month"])
    )

    matched = locust_dates.intersection(weather_dates)
    unmatched = locust_dates.difference(weather_dates)

    print(f"\n{state}")
    print("Total locust months:", len(locust_dates))
    print("Matched months:", len(matched))
    print("Unmatched months:", sorted(unmatched))
    print("Matched date range:",
          min(matched) if matched else None,
          "to",
          max(matched) if matched else None)