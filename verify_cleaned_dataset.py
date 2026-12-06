import pandas as pd

# Load cleaned dataset
df = pd.read_csv("data/processed/India_Locust_ML_cleaned.csv")

print("DATASET SHAPE")
print(df.shape)

print("\nCOLUMN INFORMATION")
print(df.info())

print("\nMISSING VALUES")
print(df.isnull().sum())

print("\nDUPLICATE ROWS")
print(df.duplicated().sum())

print("\nLABEL DISTRIBUTION")
print(df["LOCUSTPRESENT"].value_counts())