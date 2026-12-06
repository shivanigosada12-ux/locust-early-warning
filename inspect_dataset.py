
import pandas as pd

# 1. Load the dataset
df = pd.read_csv("data/raw/India_Locust_ML.csv")

# 2. Display the first five records
print("\nFIRST FIVE RECORDS")
print(df.head())

# 3. Check the number of rows and columns
print("\nDATASET SHAPE")
print(df.shape)

# 4. Display column names
print("\nCOLUMN NAMES")
print(df.columns)

# 5. Check data types and non-null values
print("\nDATASET INFORMATION")
df.info()

# 6. Check missing values
print("\nMISSING VALUES")
print(df.isnull().sum())

# 7. Check duplicate records
print("\nDUPLICATE RECORDS")
print(df.duplicated().sum())

# 8. Statistical summary
print("\nSTATISTICAL SUMMARY")
print(df.describe())

# 9. Check unique regions
print("\nREGIONS")
print(df["REGION"].unique())

# 10. Check locust presence distribution
print("\nLOCUST PRESENCE DISTRIBUTION")
print(df["LOCUSTPRESENT"].value_counts())