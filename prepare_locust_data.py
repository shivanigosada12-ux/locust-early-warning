import pandas as pd

# Load merged historical dataset
df = pd.read_csv(
    "data/processed/Locust_Weather_ML_Dataset.csv"
)

results = []

for state in ["Gujarat", "Rajasthan"]:

    data = df[df["REGION"] == state].copy()

    data = data.sort_values(
        ["STARTYEAR", "STARTMONTH"]
    ).reset_index(drop=True)

    # Convert year and month into continuous month numbers
    dates = data["STARTYEAR"] * 12 + data["STARTMONTH"]

    # Get next month's date and locust label
    data["NEXT_DATE"] = dates.shift(-1)
    data["TARGET_LOCUSTPRESENT"] = (
        data["LOCUSTPRESENT"].shift(-1)
    )

    # Keep only consecutive monthly records
    valid = (data["NEXT_DATE"] - dates) == 1

    data = data[valid].copy()

    # Save the next month's target date
    data["TARGET_YEAR"] = (
        data["STARTYEAR"] * 12 + data["STARTMONTH"] + 1
    )

    data["TARGET_YEAR"] = (
        (data["TARGET_YEAR"] - 1) // 12
    )

    data["TARGET_MONTH"] = (
        (data["STARTMONTH"] % 12) + 1
    )

    results.append(data)

# Combine both states
early_warning = pd.concat(results, ignore_index=True)

# Remove current-month locust label and temporary columns
early_warning = early_warning.drop(
    columns=["LOCUSTPRESENT", "NEXT_DATE"]
)

# Save new dataset
output_file = (
    "data/processed/Locust_Early_Warning_Dataset.csv"
)

early_warning.to_csv(output_file, index=False)

print("EARLY WARNING DATASET CREATED!")
print("Shape:", early_warning.shape)

print("\nTarget distribution:")
print(early_warning["TARGET_LOCUSTPRESENT"].value_counts())

print("\nRecords by state:")
print(early_warning["REGION"].value_counts())

print("\nMissing values:")
print(early_warning.isnull().sum())

print("\nSaved to:", output_file)