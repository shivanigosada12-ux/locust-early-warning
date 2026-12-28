import pandas as pd
import folium
import json
import os
from branca.colormap import LinearColormap

# Project paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NDVI_FILE = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "ndvi",
    "ndvi_2019_2023_mapped.csv"
)

BOUNDARY_DIR = os.path.join(
    BASE_DIR,
    "data",
    "boundaries"
)

OUTPUT_DIR = os.path.join(BASE_DIR, "static")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_ndvi_map(location="Gujarat", year="2023"):

    if location not in ["Gujarat", "Rajasthan"]:
        raise ValueError("Location must be Gujarat or Rajasthan.")

    # Load NDVI dataset
    df = pd.read_csv(NDVI_FILE)

    # Filter selected state
    df = df[df["state"] == location].copy()

    # Filter selected year
    if year != "all":
        df = df[df["year"] == int(year)]

    # Calculate average NDVI for each district
    district_data = (
        df.groupby("district")["ndvi"]
        .mean()
        .to_dict()
    )

    # Load district boundaries
    boundary_file = os.path.join(
        BOUNDARY_DIR,
        location.lower() + ".geojson"
    )

    with open(boundary_file, "r", encoding="utf-8") as file:
        geo_data = json.load(file)

    # Attach NDVI value to each district feature for interactive tooltips
    for feature in geo_data.get("features", []):
        district = feature["properties"].get("district")
        value = district_data.get(district)
        if value is None or pd.isna(value):
            feature["properties"]["ndvi_display"] = "No data"
        else:
            feature["properties"]["ndvi_display"] = f"{float(value):.4f}"

    # Create map
    map_center = (
        [22.5, 72.0] if location == "Gujarat"
        else [26.5, 73.8]
    )

    ndvi_map = folium.Map(
        location=map_center,
        zoom_start=6,
        tiles="OpenStreetMap"
    )

    # NDVI color scale
    colormap = LinearColormap(
        colors=["red", "orange", "yellow", "lightgreen", "green"],
        vmin=0,
        vmax=0.8,
        caption="Average NDVI"
    )

    # Style each district
    def style_function(feature):

        district = feature["properties"]["district"]

        value = district_data.get(district)

        if value is None or pd.isna(value):
            return {
                "fillColor": "#808080",
                "color": "black",
                "weight": 1,
                "fillOpacity": 0.4
            }

        return {
            "fillColor": colormap(value),
            "color": "black",
            "weight": 1,
            "fillOpacity": 0.7
        }

    # Add district boundaries
    folium.GeoJson(
        geo_data,
        name="District NDVI",
        style_function=style_function,

        tooltip=folium.GeoJsonTooltip(
            fields=["district", "ndvi_display"],
            aliases=["District:", "Avg NDVI:"],
            localize=True
        )
    ).add_to(ndvi_map)

    # Add legend
    colormap.add_to(ndvi_map)

    # Add map controls
    folium.LayerControl().add_to(ndvi_map)

    # Save map
    output_file = os.path.join(
        OUTPUT_DIR,
        "ndvi_map.html"
    )

    ndvi_map.save(output_file)

    print("NDVI MAP GENERATED SUCCESSFULLY!")
    print("Location:", location)
    print("Year:", year)
    print("Districts with NDVI data:", len(district_data))
    print("Saved at:", output_file)


# Generate a test map
if __name__ == "__main__":

    generate_ndvi_map(
        location="Gujarat",
        year="2023"
    )