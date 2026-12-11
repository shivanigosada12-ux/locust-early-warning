import pandas as pd

# District name corrections
district_mapping = {

    # Gujarat
    "Ahmadabad": "Ahmedabad",
    "Banas Kantha": "Banaskantha",
    "Kachchh": "Kutch",
    "Mahesana": "Mehsana",
    "Panch Mahals": "Panchmahal",
    "Sabar Kantha": "Sabarkantha",
    "The Dangs": "Dang",

    # Rajasthan
    "Chittaurgarh": "Chittorgarh",
    "Dhaulpur": "Dholpur",
    "Jalor": "Jalore",
    "Jhunjhunun": "Jhunjhunu"
}


def standardize_district(name):
    name = str(name).strip()
    return district_mapping.get(name, name)


# Load NDVI dataset
file_path = "data/processed/ndvi/ndvi_2019_2023.csv"

df = pd.read_csv(file_path)

# Standardize district names
df["district"] = df["district"].apply(standardize_district)

# Save corrected dataset
output_path = "data/processed/ndvi/ndvi_2019_2023_mapped.csv"

df.to_csv(output_path, index=False)

print("District names standardized successfully!")

print("\nGujarat districts:")
print(sorted(df[df["state"] == "Gujarat"]["district"].unique()))

print("\nRajasthan districts:")
print(sorted(df[df["state"] == "Rajasthan"]["district"].unique()))

print("\nNew dataset saved at:")
print(output_path)