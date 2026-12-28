import pandas as pd

raw = pd.read_csv("data/raw/India_Locust_ML.csv")

cleaned = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

for name, df in [("RAW", raw), ("CLEANED", cleaned)]:
    print(f"\n{name} DATASET")
    print("Maximum TMAX:", df["TMAX"].max())
    print("Minimum TMAX:", df["TMAX"].min())

    unusual = df[df["TMAX"] > 46.71]

    print("Records above 46.71:", len(unusual))
    print(unusual[
        ["REGION", "STARTYEAR", "STARTMONTH", "TMAX"]
    ])
    