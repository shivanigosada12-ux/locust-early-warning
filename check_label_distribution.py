
import pandas as pd

df = pd.read_csv("data/raw/India_Locust_ML.csv")

# 1. Record counts by region and label
print("\n1. REGION-WISE RECORD COUNTS")

print(
    pd.crosstab(
        df["REGION"],
        df["LOCUSTPRESENT"]
    )
)

# 2. Record counts by month and label
print("\n2. MONTH-WISE RECORD COUNTS")

print(
    pd.crosstab(
        df["STARTMONTH"],
        df["LOCUSTPRESENT"]
    )
)

# 3. Record counts by year and label
print("\n3. YEAR-WISE RECORD COUNTS")

print(
    pd.crosstab(
        df["STARTYEAR"],
        df["LOCUSTPRESENT"]
    ).to_string()
)

# 4. Total records by year
print("\n4. TOTAL RECORDS BY YEAR")

print(
    df["STARTYEAR"]
    .value_counts()
    .sort_index()
    .to_string()
)

# 5. Overall label percentages
print("\n5. OVERALL LABEL DISTRIBUTION (%)")

print(
    df["LOCUSTPRESENT"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)
