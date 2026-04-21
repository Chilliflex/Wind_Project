
"""
data_layer/power_curve_calculator.py
Wind turbine power curve calculations
"""

import math
from typing import List, Tuple, Dict, Any, Optional
from utils.logger import logger

class PowerCurveCalculator:
    """Calculates power output based on turbine power curves"""
    
    @staticmethod
    def cubic_interpolation(v: float, points: List[Tuple[float, float]]) -> float:
        """
        Interpolate power from power curve using cubic method
        
        Args:
            v: Wind speed in m/s
            points: List of (wind_speed, power) tuples
            
        Returns:
            Interpolated power in MW
        """
        if not points:
            return 0.0
        
        try:
            # Find surrounding points
            for i in range(len(points) - 1):
                v1, p1 = points[i]
                v2, p2 = points[i + 1]
                
                if v1 <= v <= v2:
                    # Linear interpolation between points
                    if v2 == v1:
                        return p1
                    
                    ratio = (v - v1) / (v2 - v1)
                    power = p1 + ratio * (p2 - p1)
                    return max(power, 0.0)
            
            # Wind speed higher than last point
            if v > points[-1][0]:
                return points[-1][1]
            
            # Wind speed lower than first point
            if v < points[0][0]:
                return 0.0
            
            return 0.0
            
        except Exception as e:
            logger.warning(f"Error in cubic interpolation: {str(e)}")
            return 0.0
    
    @staticmethod
    def piecewise_power_law(wind_speed: float, cut_in: float, rated_speed: float,
                           cutout: float, rated_power: float) -> float:
        """
        Calculate power using piecewise power law model
        
        Args:
            wind_speed: Wind speed in m/s
            cut_in: Cut-in wind speed in m/s
            rated_speed: Rated wind speed in m/s
            cutout: Cut-out wind speed in m/s
            rated_power: Rated power in MW
            
        Returns:
            Power output in MW
        """
        try:
            # Region 1: Below cut-in (no generation)
            if wind_speed < cut_in:
                return 0.0
            
            # Region 4: Above cut-out (safety shutdown)
            if wind_speed > cutout:
                return 0.0
            
            # Region 3: Above rated (constant power)
            if wind_speed >= rated_speed:
                return rated_power
            
            # Region 2: Between cut-in and rated (cubic relationship)
            # P = P_rated * ((v - v_ci) / (v_r - v_ci))^3
            if wind_speed < rated_speed and wind_speed >= cut_in:
                exponent = (wind_speed - cut_in) / (rated_speed - cut_in)
                power = rated_power * (exponent ** 3)
                return max(power, 0.0)
            
            return 0.0
            
        except Exception as e:
            logger.warning(f"Error in piecewise power law: {str(e)}")
            return 0.0
    
    @staticmethod
    def calculate_with_air_density_correction(wind_speed: float, air_density: float,
                                             cut_in: float, rated_speed: float,
                                             cutout: float, rated_power: float,
                                             standard_density: float = 1.225) -> float:
        """
        Calculate power with air density correction
        
        Args:
            wind_speed: Wind speed in m/s
            air_density: Current air density in kg/m³
            cut_in: Cut-in speed
            rated_speed: Rated speed
            cutout: Cut-out speed
            rated_power: Rated power
            standard_density: Standard air density (default 1.225 kg/m³)
            
        Returns:
            Corrected power output in MW
        """
        try:
            # Get base power
            base_power = PowerCurveCalculator.piecewise_power_law(
                wind_speed, cut_in, rated_speed, cutout, rated_power
            )
            
            # Apply air density correction (only in partial load region)
            if cut_in <= wind_speed < rated_speed:
                density_ratio = air_density / standard_density
                # In partial load, power scales with density (proportional to air mass)
                base_power = base_power * density_ratio
            
            # At rated power, turbine regulates to constant output
            if wind_speed >= rated_speed and wind_speed < cutout:
                # Small correction due to density effects on pitch control
                base_power = rated_power * (air_density / standard_density) ** 0.3
            
            return max(base_power, 0.0)
            
        except Exception as e:
            logger.warning(f"Error calculating with air density correction: {str(e)}")
            return 0.0
    
    @classmethod
    def calculate_power(cls, wind_speed: float, turbine_specs: Dict[str, Any],
                       air_density: float = 1.225,
                       wind_direction_factor: float = 1.0,
                       use_power_curve_points: bool = True) -> float:
        """
        Calculate power output for given wind speed and turbine
        
        Args:
            wind_speed: Wind speed at hub height in m/s
            turbine_specs: Dictionary with turbine parameters
            air_density: Current air density in kg/m³
            wind_direction_factor: Wind direction loss factor (0-1)
            use_power_curve_points: Use interpolation if points available
            
        Returns:
            Power output in MW
        """
        try:
            # Extract turbine parameters
            cut_in = turbine_specs.get('cut_in', 3.0)
            rated_speed = turbine_specs.get('rated_speed', 12.0)
            cutout = turbine_specs.get('cutout', 25.0)
            rated_power = turbine_specs.get('rated_power', 2.5)
            power_curve_points = turbine_specs.get('power_curve_points', [])
            
            # Use power curve points if available and requested
            if use_power_curve_points and power_curve_points:
                power = cls.cubic_interpolation(wind_speed, power_curve_points)
            else:
                # Use piecewise power law model
                power = cls.calculate_with_air_density_correction(
                    wind_speed, air_density,
                    cut_in, rated_speed, cutout, rated_power
                )
            
            # Apply wind direction loss
            power = power * wind_direction_factor
            
            return max(power, 0.0)
            
        except Exception as e:
            logger.error(f"Error calculating power: {str(e)}")
            return 0.0
    
    @classmethod
    def calculate_capacity_factor(cls, power_output: float, rated_power: float) -> float:
        """
        Calculate capacity factor (normalized power output)
        
        Args:
            power_output: Current power output in MW
            rated_power: Rated power in MW
            
        Returns:
            Capacity factor (0-1)
        """
        try:
            if rated_power <= 0:
                return 0.0
            
            cf = power_output / rated_power
            return max(0.0, min(cf, 1.0))
            
        except Exception as e:
            logger.warning(f"Error calculating capacity factor: {str(e)}")
            return 0.0
    
    @classmethod
    def estimate_power_curve_points(cls, cut_in: float, rated_speed: float,
                                   cutout: float, rated_power: float,
                                   num_points: int = 25) -> List[Tuple[float, float]]:
        """
        Generate estimated power curve points using piecewise model
        
        Args:
            cut_in: Cut-in wind speed
            rated_speed: Rated wind speed
            cutout: Cut-out wind speed
            rated_power: Rated power
            num_points: Number of points to generate
            
        Returns:
            List of (wind_speed, power) tuples
        """
        try:
            points = []
            
            # Generate points from 0 to cutout
            step = (cutout - 0) / (num_points - 1)
            
            for i in range(num_points):
                v = i * step
                p = cls.piecewise_power_law(v, cut_in, rated_speed, cutout, rated_power)
                points.append((round(v, 2), round(p, 4)))
            
            return points
            
        except Exception as e:
            logger.error(f"Error estimating power curve points: {str(e)}")
            return []
