
import pandas as pd
from pathlib import Path

folder = Path("data/raw/ndvi")

files = list(folder.rglob("*.csv"))

for file in files:
    df = pd.read_csv(file)

    missing = df[df["mean"].isnull()]

    if len(missing) > 0:
        print("\n" + "=" * 60)
        print("FILE:", file.name)
        print("Missing NDVI records:", len(missing))

        print(
            missing[
                ["ADM1_NAME", "ADM2_NAME", "month", "year", "image_count"]
            ].to_string(index=False)
        )
