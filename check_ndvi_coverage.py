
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

print("TOTAL ROWS:", len(combined))

print("\nUNIQUE DISTRICTS:", combined["ADM2_NAME"].nunique())

print("\nRECORDS BY YEAR:")
print(combined.groupby("year").size())

print("\nRECORDS BY STATE:")
print(combined.groupby("ADM1_NAME").size())

print("\nRECORDS BY YEAR AND MONTH:")
print(
    combined.groupby(["year", "month"])
    .size()
    .unstack(fill_value=0)
)

print("\nDISTRICT RECORD COUNTS:")
print(combined.groupby("ADM2_NAME").size().sort_values())

print("\nCOVERAGE CHECK COMPLETED")
