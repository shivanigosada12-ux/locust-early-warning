
import pandas as pd

df = pd.read_csv("data/raw/India_Locust_ML.csv")

# Identify exact duplicate rows
duplicates = df[df.duplicated(keep=False)]

print("\n1. TOTAL DUPLICATE ROWS")
print(len(duplicates))

# Duplicate distribution by year
print("\n2. DUPLICATES BY YEAR")

print(
    duplicates.groupby("STARTYEAR")
    .size()
    .sort_index()
)

# Duplicate distribution by region
print("\n3. DUPLICATES BY REGION")

print(
    duplicates.groupby("REGION")
    .size()
    .sort_values(ascending=False)
)

# Duplicate distribution by region and year
print("\n4. DUPLICATES BY REGION AND YEAR")

print(
    duplicates.groupby(["REGION", "STARTYEAR"])
    .size()
    .to_string()
)

# Unique records after removing exact duplicates
clean_duplicates = df.drop_duplicates()

print("\n5. DATASET SIZE COMPARISON")
print("Original records:", len(df))
print("After exact duplicate removal:", len(clean_duplicates))
print("Removed records:", len(df) - len(clean_duplicates))
