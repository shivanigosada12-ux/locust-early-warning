
import pandas as pd

df = pd.read_csv("data/raw/India_Locust_ML.csv")

# Count how many times each complete record occurs
record_counts = (
    df.groupby(list(df.columns))
    .size()
    .reset_index(name="COPY_COUNT")
)

# Keep only records that occur more than once
duplicates = record_counts[
    record_counts["COPY_COUNT"] > 1
].copy()

# Calculate extra copies beyond the first occurrence
duplicates["EXTRA_COPIES"] = (
    duplicates["COPY_COUNT"] - 1
)

print("\n1. TOTAL DUPLICATE GROUPS")
print(len(duplicates))

print("\n2. TOTAL EXTRA COPIES")
print(duplicates["EXTRA_COPIES"].sum())

print("\n3. EXTRA COPIES BY REGION")

print(
    duplicates.groupby("REGION")["EXTRA_COPIES"]
    .sum()
    .sort_values(ascending=False)
)

print("\n4. EXTRA COPIES BY YEAR")

print(
    duplicates.groupby("STARTYEAR")["EXTRA_COPIES"]
    .sum()
    .sort_index()
)

print("\n5. EXTRA COPIES BY LABEL")

print(
    duplicates.groupby("LOCUSTPRESENT")["EXTRA_COPIES"]
    .sum()
)

print("\n6. DATASET SIZE AFTER EXACT DEDUPLICATION")

print("Original records:", len(df))
print("Unique records:", len(record_counts))
print("Extra copies:", duplicates["EXTRA_COPIES"].sum())
