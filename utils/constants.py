
"""
utils/constants.py
Core constants used throughout the application
"""

import math

# Physical Constants
GRAVITATIONAL_ACCELERATION = 9.81  # m/s^2
STANDARD_AIR_DENSITY = 1.225  # kg/m^3 at sea level
STANDARD_TEMPERATURE = 288.15  # K at sea level
STANDARD_PRESSURE = 101325  # Pa at sea level
GAS_CONSTANT = 287.05  # J/(kg*K) for dry air

# Wind Energy Constants
AIR_DENSITY_EXPONENT = 0.0065  # K/m for standard atmosphere
POWER_CURVE_CUBIC_POWER = 3  # v^3 relationship in power equation

# Wind Turbine Default Parameters
DEFAULT_CUT_IN = 3.0  # m/s
DEFAULT_RATED = 12.0  # m/s
DEFAULT_CUTOUT = 25.0  # m/s
DEFAULT_RATED_POWER = 2.5  # MW
DEFAULT_ROTOR_DIAMETER = 96.0  # m
DEFAULT_HUB_HEIGHT = 80.0  # m

# Wind Shear Parameters
SURFACE_ROUGHNESS_LENGTH = {
    'water': 0.0002,
    'grass': 0.01,
    'shrub': 0.05,
    'forest': 0.5,
    'urban': 1.0,
    'complex': 2.0
}

# Forecast Parameters
FORECAST_HOURS = 168  # 7 days
FORECAST_DAYS = 7
HOURLY_TIMESTEP = 1

# API Parameters
API_TIMEOUT = 30
RETRY_ATTEMPTS = 3
CACHE_DURATION = 3600  # 1 hour in seconds

# Data Processing
MISSING_VALUE_THRESHOLD = 0.1  # 10%
OUTLIER_ZSCORE = 3.0
INTERPOLATION_METHOD = 'linear'

# Uncertainty Quantification
CONFIDENCE_LEVEL = 0.95
QUANTILE_LOWER = 0.05
QUANTILE_UPPER = 0.95

# Output Parameters
CSV_DECIMAL_PLACES = 3
TIMEZONE_DEFAULT = 'UTC'

# Turbine Sector Analysis (Wind Direction)
WIND_DIRECTION_SECTORS = 8
SECTOR_ANGLES = [45 * i for i in range(WIND_DIRECTION_SECTORS)]  # 0, 45, 90, ...

# Atmospheric Stability Classes
STABILITY_CLASSES = {
    'very_unstable': -2.0,
    'unstable': -1.0,
    'neutral': 0.0,
    'stable': 1.0,
    'very_stable': 2.0
}

# Error Correction Factors
ERROR_CORRECTION_WEIGHT = 0.2  # How much error correction contributes to final prediction
BASELINE_MODEL_WEIGHT = 0.8  # How much theoretical model contributes

# Feature Scaling Parameters
FEATURE_MEAN = {
    'wind_speed_10m': 6.5,
    'wind_speed_80m': 8.2,
    'wind_direction': 180.0,
    'temperature_2m': 15.0,
    'pressure_msl': 101325.0,
    'air_density': 1.225
}

FEATURE_STD = {
    'wind_speed_10m': 2.5,
    'wind_speed_80m': 3.0,
    'wind_direction': 100.0,
    'temperature_2m': 10.0,
    'pressure_msl': 1000.0,
    'air_density': 0.05
}
