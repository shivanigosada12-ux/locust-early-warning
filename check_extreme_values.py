
import pandas as pd

df = pd.read_csv("data/raw/India_Locust_ML.csv")

features = ["PPT", "TMAX", "SOILMOISTURE"]

# 1. Display important percentiles
print("\nENVIRONMENTAL PERCENTILES")
print(df[features].quantile([0, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99, 1]))

# 2. Display the 10 highest precipitation records
print("\nHIGHEST PRECIPITATION RECORDS")
print(
    df.nlargest(10, "PPT")[
        ["REGION", "STARTYEAR", "STARTMONTH",
         "PPT", "TMAX", "SOILMOISTURE", "LOCUSTPRESENT"]
    ].to_string(index=False)
)

# 3. Display the 10 highest temperature records
print("\nHIGHEST TEMPERATURE RECORDS")
print(
    df.nlargest(10, "TMAX")[
        ["REGION", "STARTYEAR", "STARTMONTH",
         "PPT", "TMAX", "SOILMOISTURE", "LOCUSTPRESENT"]
    ].to_string(index=False)
)

# 4. Display the 10 highest soil moisture records
print("\nHIGHEST SOIL MOISTURE RECORDS")
print(
    df.nlargest(10, "SOILMOISTURE")[
        ["REGION", "STARTYEAR", "STARTMONTH",
         "PPT", "TMAX", "SOILMOISTURE", "LOCUSTPRESENT"]
    ].to_string(index=False)
)
import pandas as pd

df = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

print("TMAX SUMMARY")
print(df["TMAX"].describe())

print("\nHIGHEST 15 TEMPERATURE RECORDS")

print(
    df.nlargest(15, "TMAX")[
        ["REGION", "STARTYEAR", "STARTMONTH",
         "TMAX", "PPT", "SOILMOISTURE", "LOCUSTPRESENT"]
    ]
)

print("\nRECORDS ABOVE 46.71°C")

unusual = df[df["TMAX"] > 46.71]

print("Number of records:", len(unusual))
print(unusual)
import pandas as pd

raw = pd.read_csv("data/raw/India_Locust_ML.csv")

cleaned = pd.read_csv(
    "data/processed/India_Locust_ML_cleaned.csv"
)

print("RAW DATASET")
print("Maximum TMAX:", raw["TMAX"].max())
print("Minimum TMAX:", raw["TMAX"].min())
print("Records above 46.71:", len(raw[raw["TMAX"] > 46.71]))

print("\nCLEANED DATASET")
print("Maximum TMAX:", cleaned["TMAX"].max())
print("Minimum TMAX:", cleaned["TMAX"].min())
print("Records above 46.71:", len(cleaned[cleaned["TMAX"] > 46.71]))

print("\nRAW RECORDS WITH TMAX ABOVE 46.71")
print(raw[raw["TMAX"] > 46.71])