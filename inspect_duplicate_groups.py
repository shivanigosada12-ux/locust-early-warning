
import pandas as pd

df = pd.read_csv("data/raw/India_Locust_ML.csv")

# Find duplicate groups, keeping all copies
duplicate_rows = df[
    df.duplicated(keep=False)
].copy()

# Count copies of each complete record
grouped = (
    duplicate_rows
    .groupby(list(df.columns))
    .size()
    .reset_index(name="COPY_COUNT")
)

# Sort by most repeated records
grouped = grouped.sort_values(
    by="COPY_COUNT",
    ascending=False
)

print("\n1. MOST REPEATED RECORDS")

print(grouped.head(20).to_string(index=False))

print("\n2. DUPLICATE GROUPS BY REGION")

print(
    grouped.groupby("REGION")["COPY_COUNT"]
    .agg(["count", "sum", "max"])
)

print("\n3. DUPLICATE GROUPS BY YEAR")

print(
    grouped.groupby("STARTYEAR")["COPY_COUNT"]
    .agg(["count", "sum", "max"])
    .sort_index()
)

# Save the results for inspection
grouped.to_csv(
    "data/processed/duplicate_groups.csv",
    index=False
)

print("\nDuplicate group report saved.")
