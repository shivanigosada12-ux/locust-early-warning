import zipfile
import pandas as pd
import re
from collections import defaultdict

zip_path = "NDVI_September_December_2023 (1).zip"

with zipfile.ZipFile(zip_path, "r") as z:
    groups = defaultdict(list)

    for name in z.namelist():
        if name.endswith(".csv") and z.getinfo(name).file_size > 1000:
            clean_name = re.sub(r" \(\d+\)(?=\.csv$)", "", name)
            groups[clean_name].append(name)

    for names in groups.values():
        if len(names) > 1:
            print("\nComparing:")
            print(names)

            df1 = pd.read_csv(z.open(names[0]))
            df2 = pd.read_csv(z.open(names[1]))

            print("Same shape:", df1.shape == df2.shape)
            print("Identical data:", df1.equals(df2))

print("\nDuplicate check completed!")