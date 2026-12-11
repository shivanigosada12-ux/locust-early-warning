import pandas as pd

df = pd.read_csv(
    "data/processed/Locust_Weather_ML_Dataset.csv"
)

total_usable = 0

for state in ["Gujarat", "Rajasthan"]:

    data = df[df["REGION"] == state].copy()

    data = data.sort_values(
        ["STARTYEAR", "STARTMONTH"]
    ).reset_index(drop=True)

    current_date = (
        data["STARTYEAR"] * 12 + data["STARTMONTH"]
    )

    next_date = current_date.shift(-1)

    consecutive = (next_date - current_date) == 1

    usable = int(consecutive.sum())

    total_usable += usable

    print(f"\n{state}")
    print("Available records:", len(data))
    print("Usable next-month records:", usable)

print("\nTOTAL USABLE RECORDS:", total_usable)