import pandas as pd

df = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

year_counts = df["STARTYEAR"].value_counts().sort_index()

print("RECORDS PER YEAR")
print(year_counts)

print("\nPERCENTAGE OF RECORDS PER YEAR")
print(
    (year_counts / len(df) * 100).round(2)
)

print("\nTOTAL RECORDS FROM 2019 AND 2020")

recent = df[df["STARTYEAR"].isin([2019, 2020])]

print(len(recent))
print("Percentage:", round(len(recent) / len(df) * 100, 2), "%")