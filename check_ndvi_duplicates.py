import pandas as pd
from pathlib import Path

folder = Path("data/raw/ndvi")
files = list(folder.rglob("*.csv"))

all_data = []

for file in files:
    df = pd.read_csv(file)

    all_data.append(
        df[["ADM1_NAME", "ADM2_NAME", "month", "year", "mean"]]
    )

combined = pd.concat(all_data, ignore_index=True)

duplicates = combined[
    combined.duplicated(
        subset=["ADM1_NAME", "ADM2_NAME", "month", "year"],
        keep=False
    )
]

print("TOTAL RECORDS:", len(combined))
print("DUPLICATE DISTRICT-MONTH RECORDS:", len(duplicates))

if len(duplicates) > 0:
    print("\nDuplicate records:")
    print(
        duplicates.sort_values(
            ["ADM1_NAME", "ADM2_NAME", "year", "month"]
        ).to_string(index=False)
    )
else:
    print("\nNo duplicate district-month records found.")

print("\nDUPLICATE CHECK COMPLETED")