
"""
data_layer/feature_engineering.py
Physics-based feature engineering for wind energy prediction
"""

import math
from typing import Dict, List, Any, Optional
from utils.logger import logger
from utils.constants import (
    STANDARD_AIR_DENSITY, STANDARD_PRESSURE, STANDARD_TEMPERATURE,
    GAS_CONSTANT, AIR_DENSITY_EXPONENT, SURFACE_ROUGHNESS_LENGTH
)

class FeatureEngineer:
    """Derives physics-based features from raw weather data"""
    
    @staticmethod
    def calculate_air_density(temperature_c: float, pressure_pa: float,
                             humidity: float = 50.0) -> float:
        """
        Calculate air density using ideal gas law with humidity correction
        
        Args:
            temperature_c: Temperature in Celsius
            pressure_pa: Pressure in Pascal
            humidity: Relative humidity in percent
            
        Returns:
            Air density in kg/m³
        """
        try:
            # Convert to Kelvin
            temp_k = temperature_c + 273.15
            
            # Water vapor partial pressure (approximation)
            e_s = 6.112 * math.exp((17.67 * temperature_c) / (temperature_c + 243.5))
            e = (humidity / 100.0) * e_s
            
            # Dry air and water vapor partial pressures
            p_dry = (pressure_pa - e * 100) / 100  # Convert to hPa
            p_vapor = (e * 100) / 100
            
            # Density calculation
            rho_dry = (p_dry * 100) / (GAS_CONSTANT * temp_k)
            rho_vapor = (p_vapor * 100) / (461.5 * temp_k)
            
            rho = rho_dry + rho_vapor
            
            return max(rho, 0.8)  # Minimum reasonable value
            
        except Exception as e:
            logger.warning(f"Error calculating air density: {str(e)}. Using standard value.")
            return STANDARD_AIR_DENSITY
    
    @staticmethod
    def calculate_wind_shear_exponent(wind_speed_10m: float, wind_speed_hub: float,
                                      hub_height: float, surface_type: str = 'grass') -> float:
        """
        Calculate wind shear exponent (alpha)
        
        Args:
            wind_speed_10m: Wind speed at 10m in m/s
            wind_speed_hub: Wind speed at hub height in m/s
            hub_height: Hub height in m
            surface_type: Surface roughness type
            
        Returns:
            Wind shear exponent
        """
        try:
            if wind_speed_10m <= 0.1 or wind_speed_hub <= 0.1:
                return 0.2  # Default value for calm conditions
            
            # Get surface roughness length
            z0 = SURFACE_ROUGHNESS_LENGTH.get(surface_type, 0.01)
            
            # Calculate shear exponent using logarithmic wind profile
            ratio = wind_speed_hub / wind_speed_10m
            if ratio <= 0:
                return 0.2
            
            log_ratio = math.log(ratio)
            log_height = math.log(hub_height / 10.0)
            
            if abs(log_height) < 0.01:
                return 0.2
            
            alpha = log_ratio / log_height
            
            # Typical shear exponent range: 0.1 to 0.4
            alpha = max(0.05, min(alpha, 0.5))
            
            return alpha
            
        except Exception as e:
            logger.warning(f"Error calculating wind shear: {str(e)}. Using default value.")
            return 0.2
    
    @staticmethod
    def estimate_hub_height_wind_speed(wind_speed_10m: float, hub_height: float,
                                       alpha: Optional[float] = None,
                                       surface_type: str = 'grass') -> float:
        """
        Estimate wind speed at hub height using power law
        
        Args:
            wind_speed_10m: Wind speed at 10m
            hub_height: Hub height in m
            alpha: Wind shear exponent (calculated if not provided)
            surface_type: Surface roughness type
            
        Returns:
            Estimated wind speed at hub height in m/s
        """
        try:
            if alpha is None:
                # Use typical value for surface type
                alpha = 0.2 if surface_type == 'grass' else 0.25
            
            # Power law: v(z) = v_10 * (z/10)^alpha
            height_ratio = hub_height / 10.0
            
            if height_ratio <= 0:
                return wind_speed_10m
            
            v_hub = wind_speed_10m * (height_ratio ** alpha)
            
            return max(v_hub, 0.0)
            
        except Exception as e:
            logger.warning(f"Error estimating hub height wind speed: {str(e)}")
            return wind_speed_10m
    
    @staticmethod
    def calculate_turbulence_intensity(cloud_cover: float, wind_speed: float) -> float:
        """
        Estimate turbulence intensity from cloud cover and wind speed
        
        Args:
            cloud_cover: Cloud cover percentage (0-100)
            wind_speed: Wind speed in m/s
            
        Returns:
            Turbulence intensity (0-1)
        """
        try:
            # Base turbulence from cloud cover (unstable when cloudy)
            cloud_factor = cloud_cover / 100.0
            base_turbulence = 0.12 + (cloud_factor * 0.08)
            
            # Reduce turbulence in high wind (stronger mixing)
            if wind_speed > 10:
                wind_factor = 0.9
            elif wind_speed > 5:
                wind_factor = 0.95
            else:
                wind_factor = 1.0
            
            ti = base_turbulence * wind_factor
            
            # Typical range: 0.05 to 0.25
            ti = max(0.05, min(ti, 0.30))
            
            return ti
            
        except Exception as e:
            logger.warning(f"Error calculating turbulence intensity: {str(e)}")
            return 0.12
    
    @staticmethod
    def calculate_power_density(wind_speed: float, air_density: float,
                               rotor_area: float) -> float:
        """
        Calculate power density in wind (W/m²)
        
        Args:
            wind_speed: Wind speed in m/s
            air_density: Air density in kg/m³
            rotor_area: Rotor area in m²
            
        Returns:
            Power density in W/m²
        """
        try:
            # Power = 0.5 * rho * A * v^3
            power = 0.5 * air_density * rotor_area * (wind_speed ** 3)
            return max(power, 0.0)
        except Exception as e:
            logger.warning(f"Error calculating power density: {str(e)}")
            return 0.0
    
    @staticmethod
    def estimate_wind_direction_loss(wind_direction: float, turbine_yaw: float = 0.0) -> float:
        """
        Estimate power loss due to wind direction (yaw angle)
        
        Args:
            wind_direction: Wind direction in degrees (0-360)
            turbine_yaw: Turbine yaw angle in degrees
            
        Returns:
            Loss factor (0-1, where 1 = no loss, 0 = complete loss)
        """
        try:
            # Calculate angle difference
            angle_diff = abs(wind_direction - turbine_yaw)
            
            # Handle wraparound
            if angle_diff > 180:
                angle_diff = 360 - angle_diff
            
            # Cosine-squared loss model (typical for wind turbines)
            angle_rad = math.radians(angle_diff)
            loss_factor = math.cos(angle_rad) ** 2
            
            return max(loss_factor, 0.0)
            
        except Exception as e:
            logger.warning(f"Error calculating wind direction loss: {str(e)}")
            return 1.0
    
    @classmethod
    def engineer_features(cls, weather_record: Dict[str, float],
                         turbine_specs: Dict[str, Any],
                         surface_type: str = 'grass') -> Dict[str, float]:
        """
        Calculate all physics-based features for a weather record
        
        Args:
            weather_record: Raw weather data from API
            turbine_specs: Turbine specifications
            surface_type: Surface type around turbine
            
        Returns:
            Dictionary of engineered features
        """
        try:
            wind_speed_10m = weather_record.get('wind_speed_10m', 0.0)
            wind_direction_10m = weather_record.get('wind_direction_10m', 0.0)
            temperature = weather_record.get('temperature_2m', 15.0)
            pressure = weather_record.get('pressure_msl', 101325.0)
            humidity = weather_record.get('relative_humidity_2m', 50.0)
            cloud_cover = weather_record.get('cloud_cover', 50.0)
            
            hub_height = turbine_specs.get('hub_height', 80.0)
            rotor_diameter = turbine_specs.get('rotor_diameter', 80.0)
            
            rotor_area = math.pi * (rotor_diameter / 2) ** 2
            
            # Calculate derived features
            air_density = cls.calculate_air_density(temperature, pressure, humidity)
            
            wind_speed_hub = cls.estimate_hub_height_wind_speed(wind_speed_10m, hub_height,
                                                               surface_type=surface_type)
            
            shear_exp = cls.calculate_wind_shear_exponent(wind_speed_10m, wind_speed_hub,
                                                         hub_height, surface_type)
            
            turbulence_intensity = cls.calculate_turbulence_intensity(cloud_cover, wind_speed_hub)
            
            power_density = cls.calculate_power_density(wind_speed_hub, air_density, rotor_area)
            
            wind_direction_loss = cls.estimate_wind_direction_loss(wind_direction_10m)
            
            return {
                'air_density': air_density,
                'wind_speed_hub': wind_speed_hub,
                'wind_shear_exponent': shear_exp,
                'turbulence_intensity': turbulence_intensity,
                'power_density': power_density,
                'wind_direction_loss': wind_direction_loss,
                'rotor_area': rotor_area
            }
            
        except Exception as e:
            logger.error(f"Error engineering features: {str(e)}")
            return {}
