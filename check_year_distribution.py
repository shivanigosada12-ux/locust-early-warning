
import pandas as pd

df = pd.read_csv("data/raw/India_Locust_ML.csv")

# 1. Number of records per year
print("\nRECORDS PER YEAR")
print(df["STARTYEAR"].value_counts().sort_index())

# 2. Number of records per year and region
print("\nRECORDS PER YEAR AND REGION")
print(
    df.groupby(["STARTYEAR", "REGION"])
      .size()
      .unstack(fill_value=0)
)

# 3. Records per year after removing exact duplicates
clean_view = df.drop_duplicates()

print("\nUNIQUE RECORDS PER YEAR")
print(clean_view["STARTYEAR"].value_counts().sort_index())

# 4. Check whether labels conflict within the same
# region-year-month combination
label_counts = (
    df.groupby(["REGION", "STARTYEAR", "STARTMONTH"])["LOCUSTPRESENT"]
      .nunique()
)

print("\nGROUPS WITH CONFLICTING LOCUST LABELS")
print(label_counts[label_counts > 1])

print("\nTOTAL CONFLICTING GROUPS")
print((label_counts > 1).sum())
