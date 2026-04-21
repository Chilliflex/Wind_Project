
"""
utils/validators.py
Input validation and data quality checks
"""

from typing import Tuple, Dict, Any
import math
from utils.logger import logger

class InputValidator:
    """Validates all user inputs and data"""
    
    @staticmethod
    def validate_coordinates(latitude: float, longitude: float) -> Tuple[bool, str]:
        """
        Validate latitude and longitude
        
        Args:
            latitude: Value between -90 and 90
            longitude: Value between -180 and 180
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(latitude, (int, float)):
            return False, "Latitude must be a number"
        if not isinstance(longitude, (int, float)):
            return False, "Longitude must be a number"
        
        if latitude < -90 or latitude > 90:
            return False, f"Latitude must be between -90 and 90, got {latitude}"
        if longitude < -180 or longitude > 180:
            return False, f"Longitude must be between -180 and 180, got {longitude}"
        
        return True, "Valid coordinates"
    
    @staticmethod
    def validate_turbine_specs(specs: Dict[str, float]) -> Tuple[bool, str]:
        """
        Validate turbine specifications
        
        Args:
            specs: Dictionary with turbine parameters
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_fields = ['cut_in', 'rated_speed', 'cutout', 'rated_power', 
                          'rotor_diameter', 'hub_height']
        
        for field in required_fields:
            if field not in specs:
                return False, f"Missing required field: {field}"
        
        cut_in = specs['cut_in']
        rated = specs['rated_speed']
        cutout = specs['cutout']
        power = specs['rated_power']
        diameter = specs['rotor_diameter']
        height = specs['hub_height']
        
        if cut_in < 0 or cut_in > 5:
            return False, f"Cut-in speed should be 0-5 m/s, got {cut_in}"
        if rated <= cut_in or rated > 30:
            return False, f"Rated speed should be between {cut_in} and 30 m/s, got {rated}"
        if cutout <= rated or cutout > 40:
            return False, f"Cut-out speed should be > {rated} and <= 40 m/s, got {cutout}"
        if power <= 0 or power > 15:
            return False, f"Rated power should be 0-15 MW, got {power}"
        if diameter <= 0 or diameter > 300:
            return False, f"Rotor diameter should be 0-300 m, got {diameter}"
        if height <= 0 or height > 200:
            return False, f"Hub height should be 0-200 m, got {height}"
        
        return True, "Valid turbine specifications"
    
    @staticmethod
    def validate_wind_direction(direction: float) -> Tuple[bool, str]:
        """
        Validate wind direction (0-360 degrees)
        
        Args:
            direction: Wind direction in degrees
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(direction, (int, float)):
            return False, "Wind direction must be a number"
        
        if direction < 0 or direction > 360:
            return False, f"Wind direction must be 0-360 degrees, got {direction}"
        
        return True, "Valid wind direction"
    
    @staticmethod
    def validate_forecast_days(days: int) -> Tuple[bool, str]:
        """
        Validate forecast horizon
        
        Args:
            days: Number of days to forecast
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(days, int):
            return False, "Forecast days must be an integer"
        
        if days < 1 or days > 7:
            return False, f"Forecast days must be 1-7, got {days}"
        
        return True, "Valid forecast horizon"

class DataQualityChecker:
    """Checks data quality and handles anomalies"""
    
    @staticmethod
    def detect_outliers(data: list, threshold: float = 3.0) -> list:
        """
        Detect outliers using z-score method
        
        Args:
            data: List of values
            threshold: Z-score threshold
            
        Returns:
            List of boolean flags (True = outlier)
        """
        if len(data) < 2:
            return [False] * len(data)
        
        import statistics
        mean = statistics.mean(data)
        stdev = statistics.stdev(data) if len(data) > 1 else 0
        
        if stdev == 0:
            return [False] * len(data)
        
        outliers = [abs((x - mean) / stdev) > threshold for x in data]
        return outliers
    
    @staticmethod
    def check_missing_values(data: list) -> float:
        """
        Calculate percentage of missing values
        
        Args:
            data: List of values
            
        Returns:
            Percentage of None/NaN values
        """
        if len(data) == 0:
            return 0.0
        
        missing = sum(1 for x in data if x is None or (isinstance(x, float) and math.isnan(x)))
        return (missing / len(data)) * 100.0
