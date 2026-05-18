import cdsapi

# ── Initialize the CDS client ──────────────────────────────────────────
# Requires ~/.cdsapirc file with your API key
# Get your key at : https://cds.climate.copernicus.eu/profile
c = cdsapi.Client()

# ── Download ERA5-Land monthly data ───────────────────────────────────
c.retrieve(
    'reanalysis-era5-land-monthly-means',
    {
        'product_type': 'monthly_averaged_reanalysis',
        'variable': [
            '2m_temperature',
            'total_precipitation',
            'volumetric_soil_water_layer_1',
        ],
        'year':  [str(y) for y in range(1990, 2024)],
        'month': [f'{m:02d}' for m in range(1, 13)],
        'time':  '00:00',
        'area':  [45, -20, -5, 55],   # N, W, S, E
        'format': 'netcdf',
    },
    'era5_combined_1990_2023.nc'
)

print('Download complete.')