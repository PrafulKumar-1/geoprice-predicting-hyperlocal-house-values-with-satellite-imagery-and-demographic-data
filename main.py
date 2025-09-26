import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
import rasterio
from rasterio.features import rasterize
from shapely.geometry import Polygon
import geopandas as gpd

# Generate synthetic data
np.random.seed(42)

# Number of houses
n_houses = 100

# Generate random coordinates (longitude and latitude)
longitudes = np.random.uniform(-74.05, -73.90, n_houses)
latitudes = np.random.uniform(40.70, 40.80, n_houses)

# Generate random demographic features
population_density = np.random.randint(5000, 20000, n_houses)
median_income = np.random.randint(40000, 120000, n_houses)
crime_rate = np.random.uniform(0.01, 0.1, n_houses)

# Generate random satellite-derived features (NDVI - Normalized Difference Vegetation Index)
ndvi_mean = np.random.uniform(0.2, 0.8, n_houses)
ndvi_std = np.random.uniform(0.05, 0.2, n_houses)

# Generate house prices (dependent variable) based on features
house_prices = (
    500000
    + population_density * 10
    + median_income * 5
    - crime_rate * 1000000
    + ndvi_mean * 200000
    + np.random.normal(0, 50000, n_houses)
)

# Create a Pandas DataFrame
data = {
    "longitude": longitudes,
    "latitude": latitudes,
    "population_density": population_density,
    "median_income": median_income,
    "crime_rate": crime_rate,
    "ndvi_mean": ndvi_mean,
    "ndvi_std": ndvi_std,
    "house_price": house_prices,
}
df = pd.DataFrame(data)

# Feature Engineering (example: create an interaction term)
df["income_density_ratio"] = df["median_income"] / df["population_density"]

# Prepare data for modeling
X = df[
    [
        "population_density",
        "median_income",
        "crime_rate",
        "ndvi_mean",
        "ndvi_std",
        "income_density_ratio",
    ]
]
y = df["house_price"]

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train a Random Forest Regressor model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Make predictions on the test set
y_pred = model.predict(X_test)

# Evaluate the model
mse = mean_squared_error(y_test, y_pred)
print(f"Mean Squared Error: {mse}")

# --- Raster/Geospatial Simulation (Simplified) ---
# Create a dummy raster (for demonstration purposes only)
# In a real application, this would come from satellite imagery
width = 10
height = 10
transform = rasterio.transform.from_bounds(
    df['longitude'].min(), df['latitude'].min(), df['longitude'].max(), df['latitude'].max(), width, height
)

# Create a dummy raster data (NDVI)
raster_data = np.random.rand(height, width)

# Create a GeoTIFF file (in memory for this example)
with rasterio.MemoryFile() as memfile:
    with rasterio.open(
        memfile.name,
        'w',
        driver='GTiff',
        height=height,
        width=width,
        count=1,
        dtype=raster_data.dtype,
        crs='EPSG:4326',
        transform=transform,
    ) as dst:
        dst.write(raster_data, 1)

    # Example: Extract raster values at house locations (simplified)
    with rasterio.open(memfile.name) as src:
        house_coords = list(zip(df['longitude'], df['latitude']))
        raster_values = [x for x in src.sample(house_coords)]
        df['raster_value'] = [val[0] for val in raster_values]

print(df.head())