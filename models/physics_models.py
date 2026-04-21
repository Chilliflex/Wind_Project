
"""
models/physics_models.py
Main physics-based forecast engine for wind energy prediction
Updated: Confidence intervals removed
"""

import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import statistics
from data_layer.open_meteo_api import OpenMeteoAPI
from data_layer.feature_engineering import FeatureEngineer
from data_layer.power_curve_calculator import PowerCurveCalculator
from preprocessing.validator import DataValidator
from utils.validators import InputValidator
from utils.logger import logger
from utils.constants import (
    GRAVITATIONAL_ACCELERATION, STANDARD_AIR_DENSITY, STANDARD_PRESSURE,
    STANDARD_TEMPERATURE, GAS_CONSTANT, AIR_DENSITY_EXPONENT
)

class PhysicsBasedForecast:
    """
    Physics-based wind energy forecasting engine
    Calculates power output using real-time weather data and turbine specifications
    """
    
    def __init__(self, latitude: float, longitude: float, 
                 turbine_specs: Dict[str, Any], timezone: str = "UTC"):
        """
        Initialize forecast engine
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            turbine_specs: Turbine specifications dictionary
            timezone: Timezone for forecast
        """
        # Validate inputs
        is_valid, msg = InputValidator.validate_coordinates(latitude, longitude)
        if not is_valid:
            logger.error(f"Invalid coordinates: {msg}")
            raise ValueError(msg)
        
        is_valid, msg = InputValidator.validate_turbine_specs(turbine_specs)
        if not is_valid:
            logger.error(f"Invalid turbine specs: {msg}")
            raise ValueError(msg)
        
        self.latitude = latitude
        self.longitude = longitude
        self.turbine_specs = turbine_specs
        self.timezone = timezone
        self.last_forecast_data = None
        
        logger.info(f"Initialized PhysicsBasedForecast at ({latitude}, {longitude})")
    
    def get_forecast(self, days: int = 7) -> Optional[List[Dict[str, Any]]]:
        """
        Generate forecast for specified days
        
        Args:
            days: Number of forecast days (1-7)
            
        Returns:
            List of hourly forecast records with power predictions
        """
        try:
            # Validate parameters
            if days < 1 or days > 7:
                logger.warning(f"Days {days} outside range, using 7")
                days = 7
            
            # Fetch real-time weather data
            logger.info(f"Fetching weather forecast for {days} days")
            weather_data = OpenMeteoAPI.get_and_parse_forecast(
                self.latitude, self.longitude, days, self.timezone
            )
            
            if weather_data is None or len(weather_data) == 0:
                logger.error("Failed to fetch weather data")
                return None
            
            # Process each hour
            forecast_records = []
            for weather_record in weather_data:
                try:
                    # Engineer features from real-time weather data
                    features = FeatureEngineer.engineer_features(
                        weather_record, 
                        self.turbine_specs
                    )
                    
                    # Get wind direction directly from API data
                    wind_direction_10m = weather_record.get('wind_direction_10m', 0)
                    wind_direction_hub = weather_record.get('wind_direction_80m', wind_direction_10m)
                    
                    # Calculate power output
                    hub_wind_speed = features.get('wind_speed_hub', 0)
                    air_density = features.get('air_density', STANDARD_AIR_DENSITY)
                    
                    power_mw = PowerCurveCalculator.calculate_power(
                        hub_wind_speed,
                        self.turbine_specs,
                        air_density
                    )
                    
                    # Calculate capacity factor
                    rated_power = self.turbine_specs.get('rated_power', 2.5)
                    capacity_factor = PowerCurveCalculator.calculate_capacity_factor(power_mw, rated_power)
                    
                    # Build forecast record (NO confidence intervals)
                    record = {
                        'timestamp': weather_record.get('timestamp'),
                        'wind_speed_10m': weather_record.get('wind_speed_10m', 0),
                        'wind_speed_hub': features.get('wind_speed_hub', 0),
                        'wind_direction_10m': wind_direction_10m,
                        'wind_direction_hub': wind_direction_hub,
                        'wind_direction': wind_direction_10m,
                        'temperature_c': weather_record.get('temperature_2m', 0),
                        'pressure_pa': weather_record.get('pressure_msl', STANDARD_PRESSURE),
                        'humidity_percent': weather_record.get('relative_humidity_2m', 0),
                        'air_density_kg_m3': air_density,
                        'wind_shear_exponent': features.get('wind_shear_exponent', 0.2),
                        'turbulence_intensity': features.get('turbulence_intensity', 0.1),
                        'predicted_power_mw': power_mw,
                        'capacity_factor': capacity_factor
                    }
                    
                    forecast_records.append(record)
                    
                except Exception as e:
                    logger.warning(f"Error processing weather record: {str(e)}")
                    continue
            
            if len(forecast_records) == 0:
                logger.error("No valid forecast records generated")
                return None
            
            self.last_forecast_data = forecast_records
            logger.info(f"Generated {len(forecast_records)} forecast records")
            
            return forecast_records
            
        except Exception as e:
            logger.error(f"Error generating forecast: {str(e)}")
            return None
    
    def get_summary_statistics(self, forecast_data: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate summary statistics from forecast data
        
        Args:
            forecast_data: List of forecast records
            
        Returns:
            Dictionary with summary statistics
        """
        try:
            if not forecast_data or len(forecast_data) == 0:
                logger.warning("No forecast data for summary")
                return {}
            
            df = pd.DataFrame(forecast_data)
            
            # Power statistics
            power_values = df['predicted_power_mw'].tolist()
            wind_speeds = df['wind_speed_hub'].tolist()
            wind_directions = df['wind_direction'].tolist()
            
            # Calculate total energy generated over forecast period
            total_energy_mwh = df['predicted_power_mw'].sum()
            
            # Calculate statistics
            summary = {
                # Power statistics
                'power_mean_mw': statistics.mean(power_values) if power_values else 0,
                'power_max_mw': max(power_values) if power_values else 0,
                'power_min_mw': min(power_values) if power_values else 0,
                'power_stdev_mw': statistics.stdev(power_values) if len(power_values) > 1 else 0,
                
                # Wind statistics
                'wind_speed_mean_ms': statistics.mean(wind_speeds) if wind_speeds else 0,
                'wind_speed_max_ms': max(wind_speeds) if wind_speeds else 0,
                'wind_speed_min_ms': min(wind_speeds) if wind_speeds else 0,
                
                # Wind direction statistics
                'wind_direction_mean_deg': self._circular_mean(wind_directions),
                'wind_direction_dominant_deg': self._mode_angle(wind_directions),
                
                # Energy statistics
                'expected_energy_mwh': total_energy_mwh,
                'total_energy_mwh': total_energy_mwh,
                'average_hourly_power_mw': total_energy_mwh / len(forecast_data),
                
                # Forecast info
                'forecast_hours': len(forecast_data),
                'forecast_days': len(forecast_data) / 24,
            }
            
            logger.info(f"Summary statistics calculated: {total_energy_mwh:.2f} MWh total energy")
            
            return summary
            
        except Exception as e:
            logger.error(f"Error calculating summary statistics: {str(e)}")
            return {}
    
    @staticmethod
    def _circular_mean(angles: List[float]) -> float:
        """
        Calculate circular mean of angles (wind direction)
        
        Args:
            angles: List of angles in degrees (0-360)
            
        Returns:
            Mean angle in degrees
        """
        try:
            if not angles or len(angles) == 0:
                return 0
            
            import math
            
            # Convert to radians
            angles_rad = [math.radians(a) for a in angles if 0 <= a <= 360]
            
            if not angles_rad:
                return 0
            
            # Calculate mean of sin and cos
            sin_sum = sum(math.sin(a) for a in angles_rad) / len(angles_rad)
            cos_sum = sum(math.cos(a) for a in angles_rad) / len(angles_rad)
            
            # Get mean angle
            mean_rad = math.atan2(sin_sum, cos_sum)
            mean_deg = math.degrees(mean_rad)
            
            # Normalize to 0-360
            if mean_deg < 0:
                mean_deg += 360
            
            return mean_deg
            
        except Exception as e:
            logger.warning(f"Error calculating circular mean: {str(e)}")
            return 0
    
    @staticmethod
    def _mode_angle(angles: List[float]) -> float:
        """
        Calculate most common wind direction (dominant direction)
        
        Args:
            angles: List of angles in degrees
            
        Returns:
            Dominant angle in degrees
        """
        try:
            if not angles or len(angles) == 0:
                return 0
            
            # Round to nearest 45 degrees
            rounded = [round(a / 45) * 45 % 360 for a in angles if 0 <= a <= 360]
            
            if not rounded:
                return 0
            
            # Find most common
            from collections import Counter
            counts = Counter(rounded)
            mode_angle = counts.most_common(1)[0][0]
            
            return mode_angle
            
        except Exception as e:
            logger.warning(f"Error calculating mode angle: {str(e)}")
            return 0
