
import pandas as pd

# Load original dataset
df = pd.read_csv("data/raw/India_Locust_ML.csv")

# 1. Total duplicate records
print("TOTAL DUPLICATES:")
print(df.duplicated().sum())

# 2. Display some duplicate records
print("\nSAMPLE DUPLICATE RECORDS:")
print(df[df.duplicated(keep=False)].head(15))

# 3. Check records for each region
print("\nRECORDS PER REGION:")
print(df["REGION"].value_counts())

# 4. Locust presence by region
print("\nLOCUST PRESENCE BY REGION:")
print(pd.crosstab(df["REGION"], df["LOCUSTPRESENT"]))

# 5. Check year range
print("\nYEAR RANGE:")
print(df["STARTYEAR"].min(), "-", df["STARTYEAR"].max())

# 6. Check month values
print("\nMONTH VALUES:")
print(sorted(df["STARTMONTH"].unique()))

# 7. Check invalid labels
print("\nLOCUST LABEL VALUES:")
print(sorted(df["LOCUSTPRESENT"].unique()))

# 8. Check repeated region-year-month combinations
print("\nREPEATED REGION-YEAR-MONTH COMBINATIONS:")
print(
    df.groupby(["REGION", "STARTYEAR", "STARTMONTH"])
      .size()
      .sort_values(ascending=False)
      .head(15)
)

