import pandas as pd
import glob

files = glob.glob("Weather_Data/**/*.xlsx", recursive=True)

for file in files:
    print("\nFILE:", file)

    df = pd.read_excel(file, header=None)

    print("\nFIRST 6 ROWS:")
    print(df.head(6).to_string(index=False))

    print("\nCHECKING HEADER ROWS:")
    for row in range(6):
        test = pd.read_excel(file, header=row)
        print("Header row", row, ":", [repr(c) for c in test.columns])