
import pandas as pd

df = pd.read_csv("data/raw/India_Locust_ML.csv")

# 1. Statistical summary of environmental features
print("\nENVIRONMENTAL STATISTICS")
print(df[["PPT", "TMAX", "SOILMOISTURE"]].describe())

# 2. Check minimum and maximum values
for column in ["PPT", "TMAX", "SOILMOISTURE"]:
    print(f"\n{column}")
    print("Minimum:", df[column].min())
    print("Maximum:", df[column].max())

# 3. Check negative values
print("\nNEGATIVE VALUES")
print((df[["PPT", "TMAX", "SOILMOISTURE"]] < 0).sum())

# 4. Check environmental values by region
print("\nENVIRONMENTAL VALUES BY REGION")
print(
    df.groupby("REGION")[["PPT", "TMAX", "SOILMOISTURE"]]
      .agg(["min", "max", "mean"])
)

# 5. Check distinct environmental observations
print("\nDISTINCT ENVIRONMENTAL COMBINATIONS")
print(
    df[["REGION", "STARTYEAR", "STARTMONTH",
        "PPT", "TMAX", "SOILMOISTURE"]]
    .drop_duplicates()
    .shape
)
