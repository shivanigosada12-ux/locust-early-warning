
import pandas as pd

df = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

# Count the frequency of each soil moisture value
print("MOST FREQUENT SOIL MOISTURE VALUES")

print(
    df["SOILMOISTURE"]
    .value_counts()
    .head(20)
)

# Examine the repeated value 182.8
print("\nRECORDS WITH SOIL MOISTURE = 182.8")

print(
    df[df["SOILMOISTURE"] == 182.8][
        ["REGION", "STARTYEAR", "STARTMONTH",
         "PPT", "TMAX", "SOILMOISTURE",
         "LOCUSTPRESENT"]
    ].to_string(index=False)
)

# Count values above 100 by region
print("\nVALUES ABOVE 100 BY REGION")

print(
    df[df["SOILMOISTURE"] > 100]
    .groupby("REGION")
    .size()
    .sort_values(ascending=False)
)
