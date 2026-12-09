import pandas as pd

df = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

print("SOIL MOISTURE SUMMARY")
print(df["SOILMOISTURE"].describe())

print("\nUNIQUE SOIL MOISTURE VALUES")
print(df["SOILMOISTURE"].nunique())

print("\nHIGHEST 20 VALUES")

print(
    df.nlargest(20, "SOILMOISTURE")[
        ["REGION", "STARTYEAR", "STARTMONTH",
         "SOILMOISTURE", "LOCUSTPRESENT"]
    ]
)

print("\nVALUES ABOVE 100")
print(df[df["SOILMOISTURE"] > 100])