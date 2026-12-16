import rasterio
import numpy as np
from rasterio.features import shapes
from shapely.geometry import shape, LineString, MultiLineString
import fiona

input_file = r"C:\main27\tamilnadu-full-coastline\Chennai_Shoreline_Boundary_2024.tif"
output_file = r"C:\main27\tamilnadu-full-coastline\Chennai_Shoreline_Boundary_2024_Vector.gpkg"

print("Loading boundary raster...")

with rasterio.open(input_file) as src:
    raster = src.read(1)
    transform = src.transform
    crs = src.crs

    mask = raster == 1

    print("Extracting boundary geometry...")

    polygons = []

    for geom, value in shapes(
        raster,
        mask=mask,
        transform=transform,
        connectivity=8
    ):
        if value == 1:
            polygons.append(shape(geom).boundary)

print("Creating vector file...")

schema = {
    "geometry": "MultiLineString",
    "properties": {"Year": "str"}
}

with fiona.open(
    output_file,
    "w",
    driver="GPKG",
    layer="Shoreline_2024",
    crs=crs,
    schema=schema
) as dst:

    for geom in polygons:
        if geom.geom_type == "LineString":
            geom = MultiLineString([geom])

        dst.write({
            "geometry": geom.__geo_interface__,
            "properties": {"Year": "2024"}
        })

print("SUCCESS!")
print("Output:", output_file)
print("Vector file created successfully.")