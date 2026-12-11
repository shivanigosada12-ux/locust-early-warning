import zipfile
import pandas as pd

zip_path = "NDVI_September_December_2023 (1).zip"

with zipfile.ZipFile(zip_path, "r") as z:
    for name in z.namelist():
        if "May_August_2023" in name and name.endswith(".csv"):
            print("\nOriginal file:", name)

            df = pd.read_csv(z.open(name))

            print("Total records:", len(df))
            print("Missing NDVI:", df["mean"].isna().sum())
            print("Missing by month:")
            print(df.groupby("month")["mean"].apply(
                lambda x: x.isna().sum()
            ))