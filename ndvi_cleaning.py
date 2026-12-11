import zipfile
import pandas as pd
import os

zip_path = "NDVI_September_December_2023 (1).zip"

output_folder = "Cleaned_NDVI"

os.makedirs(output_folder, exist_ok=True)

processed = 0

with zipfile.ZipFile(zip_path, "r") as zip_ref:

    for filename in zip_ref.namelist():

        if not filename.endswith(".csv"):
            continue

        if zip_ref.getinfo(filename).file_size < 1000:
            continue

        print("\nProcessing:", filename)

        with zip_ref.open(filename) as file:
            df = pd.read_csv(file)

        # Clean text columns
        for col in df.select_dtypes(include="object").columns:
            if col != ".geo":
                df[col] = df[col].str.strip()

        # Convert numeric columns
        numeric_cols = [
            "ADM0_CODE", "ADM1_CODE", "ADM2_CODE",
            "Shape_Area", "Shape_Leng",
            "image_count", "mean", "month", "year"
        ]

        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(
                    df[col], errors="coerce"
                )

        # Check invalid NDVI values
        invalid = df[
            (df["mean"] < -1) |
            (df["mean"] > 1)
        ]

        # Check missing values
        missing = df["mean"].isna().sum()

        # Check exact duplicate rows
        duplicates = df.duplicated().sum()

        # Sort records
        df = df.sort_values(
            ["ADM1_NAME", "ADM2_NAME", "year", "month"]
        )

        # Save cleaned file
        output_name = os.path.basename(filename).replace(
            ".csv", "_cleaned.csv"
        )

        df.to_csv(
            os.path.join(output_folder, output_name),
            index=False
        )

        processed += 1

        print("Records:", len(df))
        print("Missing NDVI:", missing)
        print("Invalid NDVI:", len(invalid))
        print("Exact duplicates:", duplicates)

print("\nALL FILES PROCESSED!")
print("Total files processed:", processed)