import pandas as pd

df = pd.read_csv("NDVI_2023_Master.csv")

df["ndvi_missing"] = df["mean"].isna().astype(int)

df.to_csv("NDVI_2023_Master_with_flags.csv", index=False)

print("NDVI missing-value flag added!")
print("\nFlag summary:")
print(df["ndvi_missing"].value_counts())

print("\nSaved: NDVI_2023_Master_with_flags.csv")