import xarray as xr
import pandas as pd
import numpy as np

# Using the corrected filename
ds = xr.open_dataset('era5_combined_1990_2023.nc')

# Updated dictionary with Italy added
countries = {
    'Tunisia': {'lat': (30, 38),  'lon': (7, 12)},
    'Spain':   {'lat': (36, 44),  'lon': (-10, 4)},
    'Greece':  {'lat': (35, 42),  'lon': (20, 28)},
    'Italy':   {'lat': (36, 45),  'lon': (6, 19)},
}

records = []
for country, bbox in countries.items():
    # 1. Select the geographical area and calculate spatial mean
    ds_country = ds.sel(
        latitude=slice(bbox['lat'][1], bbox['lat'][0]),
        longitude=slice(bbox['lon'][0], bbox['lon'][1])
    ).mean(dim=['latitude', 'longitude'])
    
    # 2. Convert to DataFrame
    df = ds_country.to_dataframe().reset_index()
    df['country'] = country
    records.append(df)

# Combine all countries
df_final = pd.concat(records, ignore_index=True)

# 3. Time Processing (extract year, month)
df_final['valid_time'] = pd.to_datetime(df_final['valid_time'])
df_final['year'] = df_final['valid_time'].dt.year
df_final['month'] = df_final['valid_time'].dt.month

# 4. Unit Conversion
# Temperature: Kelvin -> Celsius
if 't2m' in df_final.columns:
    df_final['t2m_celsius'] = df_final['t2m'] - 273.15
# Precipitation: m -> mm
if 'tp' in df_final.columns:
    df_final['tp_mm'] = df_final['tp'] * 1000

# 5. Add Seasons
def get_season(m):
    if m in [12, 1, 2]: return 'Hiver'
    if m in [3, 4, 5]:  return 'Printemps'
    if m in [6, 7, 8]:  return 'Ete'
    return 'Automne'
df_final['season'] = df_final['month'].apply(get_season)

print(f"Final shape: {df_final.shape}")
# Save to the monthly CSV
df_final.to_csv('../data/era5_by_country_monthly.csv', index=False)
print("Saved to ../data/era5_by_country_monthly.csv")
