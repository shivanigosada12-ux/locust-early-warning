import pandas as pd

df = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

# Count records for each region and year
print("RECORD COUNT BY REGION AND YEAR")

print(
    pd.crosstab(
        df["REGION"],
        df["STARTYEAR"]
    )
)

# Check locust labels for each region in 2019 and 2020
recent = df[df["STARTYEAR"].isin([2019, 2020])]

print("\nLABEL DISTRIBUTION BY REGION IN 2019–2020")

print(
    pd.crosstab(
        recent["REGION"],
        recent["LOCUSTPRESENT"]
    )
)