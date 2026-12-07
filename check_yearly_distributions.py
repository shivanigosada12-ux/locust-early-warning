import pandas as pd

df = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

year_labels = pd.crosstab(
    df["STARTYEAR"],
    df["LOCUSTPRESENT"]
)

year_labels.columns = ["No Locust (0)", "Locust Present (1)"]

print("LOCUST LABEL DISTRIBUTION BY YEAR")
print(year_labels)

print("\nYEAR-WISE POSITIVE PERCENTAGE")

positive_percentage = (
    df.groupby("STARTYEAR")["LOCUSTPRESENT"]
    .mean()
    .mul(100)
    .round(2)
)

print(positive_percentage)
print("\nREGION-WISE LABEL DISTRIBUTION")

region_labels = pd.crosstab(
    df["REGION"],
    df["LOCUSTPRESENT"]
)

region_labels.columns = [
    "No Locust (0)",
    "Locust Present (1)"
]

print(region_labels)

print("\nREGION-WISE POSITIVE PERCENTAGE")

print(
    df.groupby("REGION")["LOCUSTPRESENT"]
    .mean()
    .mul(100)
    .round(2)
)