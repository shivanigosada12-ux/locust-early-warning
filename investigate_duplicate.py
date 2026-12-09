
import pandas as pd

# Load the original dataset, not the cleaned one
df = pd.read_csv("data/raw/India_Locust_ML.csv")

print("ORIGINAL DATASET:", df.shape)

# Find exact duplicate rows
duplicate_mask = df.duplicated(keep=False)
duplicates = df[duplicate_mask].copy()

print("\nTOTAL ROWS INVOLVED IN DUPLICATES:", len(duplicates))

# Count occurrences of each complete record
frequency = (
    df.groupby(list(df.columns), dropna=False)
    .size()
    .reset_index(name="FREQUENCY")
)

repeated = frequency[frequency["FREQUENCY"] > 1]

print("\nNUMBER OF DISTINCT REPEATED RECORDS:")
print(len(repeated))

print("\nTOP 20 MOST REPEATED COMPLETE RECORDS:")
print(
    repeated.sort_values("FREQUENCY", ascending=False)
    .head(20)
    .to_string(index=False)
)

print("\nDUPLICATE RECORDS BY REGION:")
print(
    duplicates["REGION"].value_counts()
)

print("\nDUPLICATE RECORDS BY YEAR:")
print(
    duplicates["STARTYEAR"].value_counts().sort_index()
)

print("\nDUPLICATE RECORDS BY LABEL:")
print(
    duplicates["LOCUSTPRESENT"].value_counts()
)
