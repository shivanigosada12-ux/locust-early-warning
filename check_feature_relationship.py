
import pandas as pd

# Load the selected locust dataset
df = pd.read_csv("data/raw/India_Locust_ML.csv")

# Environmental features
features = ["PPT", "TMAX", "SOILMOISTURE"]

# 1. Average environmental values by locust presence
print("\n1. AVERAGE ENVIRONMENTAL VALUES BY LOCUST PRESENCE")

print(
    df.groupby("LOCUSTPRESENT")[features]
    .mean()
    .round(2)
)

# 2. Median environmental values by locust presence
print("\n2. MEDIAN ENVIRONMENTAL VALUES BY LOCUST PRESENCE")

print(
    df.groupby("LOCUSTPRESENT")[features]
    .median()
    .round(2)
)

# 3. Locust presence percentage by region
print("\n3. LOCUST PRESENCE BY REGION (%)")

region_data = pd.crosstab(
    df["REGION"],
    df["LOCUSTPRESENT"],
    normalize="index"
) * 100

print(region_data.round(2))

# 4. Locust presence percentage by month
print("\n4. LOCUST PRESENCE BY MONTH (%)")

month_data = pd.crosstab(
    df["STARTMONTH"],
    df["LOCUSTPRESENT"],
    normalize="index"
) * 100

print(month_data.round(2))

# 5. Number of positive and negative records
print("\n5. LOCUST RECORD COUNTS")

print(df["LOCUSTPRESENT"].value_counts().sort_index())
