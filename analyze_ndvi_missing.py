
import pandas as pd

file = "data/processed/ndvi/ndvi_2019_2023.csv"

df = pd.read_csv(file)

print("TOTAL MISSING NDVI:", df["ndvi"].isnull().sum())

print("\nMISSING VALUES BY STATE:")
print(
    df.groupby("state")["ndvi"]
    .apply(lambda x: x.isnull().sum())
)

print("\nMISSING VALUES BY YEAR:")
print(
    df.groupby("year")["ndvi"]
    .apply(lambda x: x.isnull().sum())
)

print("\nMISSING VALUES BY MONTH:")
print(
    df.groupby("month")["ndvi"]
    .apply(lambda x: x.isnull().sum())
)

print("\nMISSING VALUES BY STATE AND MONTH:")
print(
    df.assign(missing=df["ndvi"].isnull())
    .pivot_table(
        index="state",
        columns="month",
        values="missing",
        aggfunc="sum",
        fill_value=0
    )
)

print("\nMISSING VALUE ANALYSIS COMPLETED")
