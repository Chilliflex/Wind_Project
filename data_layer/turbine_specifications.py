
"""
data_layer/turbine_specifications.py
Database of turbine specifications and power curves
"""

from typing import Dict, Any, Optional
from utils.logger import logger

class TurbineSpecifications:
    """Manages turbine specifications and presets"""
    
    # Common turbine presets
    TURBINE_PRESETS = {
        'siemens_sg_25_70': {
            'name': 'Siemens SG 2.5-70',
            'manufacturer': 'Siemens',
            'rated_power': 2.5,
            'rotor_diameter': 70.0,
            'hub_height': 80.0,
            'cut_in': 3.5,
            'rated_speed': 12.5,
            'cutout': 25.0,
            'power_curve_points': [
                (3.5, 0.0), (4.0, 0.05), (5.0, 0.15), (6.0, 0.30),
                (7.0, 0.50), (8.0, 0.75), (9.0, 1.10), (10.0, 1.50),
                (11.0, 1.90), (12.5, 2.50), (13.0, 2.50), (25.0, 0.0)
            ]
        },
        'ge_2_75_103': {
            'name': 'GE 2.75-103',
            'manufacturer': 'General Electric',
            'rated_power': 2.75,
            'rotor_diameter': 103.0,
            'hub_height': 80.0,
            'cut_in': 3.0,
            'rated_speed': 12.0,
            'cutout': 25.0,
            'power_curve_points': [
                (3.0, 0.0), (3.5, 0.03), (4.5, 0.12), (5.5, 0.25),
                (6.5, 0.45), (7.5, 0.68), (8.5, 0.98), (9.5, 1.35),
                (10.5, 1.75), (11.5, 2.25), (12.0, 2.75), (13.0, 2.75), (25.0, 0.0)
            ]
        },
        'vestas_v117_35': {
            'name': 'Vestas V117 3.5 MW',
            'manufacturer': 'Vestas',
            'rated_power': 3.5,
            'rotor_diameter': 117.0,
            'hub_height': 92.0,
            'cut_in': 3.0,
            'rated_speed': 11.5,
            'cutout': 25.0,
            'power_curve_points': [
                (3.0, 0.0), (4.0, 0.08), (5.0, 0.20), (6.0, 0.38),
                (7.0, 0.60), (8.0, 0.88), (9.0, 1.25), (10.0, 1.70),
                (11.0, 2.25), (11.5, 3.50), (12.5, 3.50), (25.0, 0.0)
            ]
        },
        'enercon_e82_e2': {
            'name': 'Enercon E82/2.5',
            'manufacturer': 'Enercon',
            'rated_power': 2.5,
            'rotor_diameter': 82.0,
            'hub_height': 76.0,
            'cut_in': 2.0,
            'rated_speed': 13.0,
            'cutout': 25.0,
            'power_curve_points': [
                (2.0, 0.0), (3.0, 0.01), (4.0, 0.05), (5.0, 0.15),
                (6.0, 0.30), (7.0, 0.50), (8.0, 0.75), (9.0, 1.10),
                (10.0, 1.50), (11.0, 1.95), (12.0, 2.35), (13.0, 2.50), (25.0, 0.0)
            ]
        },
        'nordex_n117_30': {
            'name': 'Nordex N117/3.0',
            'manufacturer': 'Nordex',
            'rated_power': 3.0,
            'rotor_diameter': 117.0,
            'hub_height': 85.0,
            'cut_in': 2.5,
            'rated_speed': 12.5,
            'cutout': 25.0,
            'power_curve_points': [
                (2.5, 0.0), (3.5, 0.05), (4.5, 0.15), (5.5, 0.30),
                (6.5, 0.50), (7.5, 0.75), (8.5, 1.05), (9.5, 1.45),
                (10.5, 1.85), (11.5, 2.35), (12.5, 3.00), (13.5, 3.00), (25.0, 0.0)
            ]
        },
        'mhi_vestas_10mw': {
            'name': 'MHI Vestas 10 MW',
            'manufacturer': 'MHI Vestas',
            'rated_power': 10.0,
            'rotor_diameter': 178.0,
            'hub_height': 110.0,
            'cut_in': 2.0,
            'rated_speed': 11.0,
            'cutout': 25.0,
            'power_curve_points': [
                (2.0, 0.0), (3.0, 0.1), (4.0, 0.3), (5.0, 0.7),
                (6.0, 1.3), (7.0, 2.2), (8.0, 3.3), (9.0, 5.0),
                (10.0, 7.2), (11.0, 10.0), (12.0, 10.0), (25.0, 0.0)
            ]
        }
    }
    
    @classmethod
    def get_preset(cls, turbine_id: str) -> Optional[Dict[str, Any]]:
        """
        Get turbine preset by ID
        
        Args:
            turbine_id: Turbine identifier
            
        Returns:
            Turbine specification dictionary or None
        """
        if turbine_id in cls.TURBINE_PRESETS:
            return cls.TURBINE_PRESETS[turbine_id].copy()
        logger.warning(f"Turbine preset '{turbine_id}' not found")
        return None
    
    @classmethod
    def list_presets(cls) -> Dict[str, str]:
        """
        List all available turbine presets
        
        Returns:
            Dictionary of turbine_id: turbine_name
        """
        return {k: v['name'] for k, v in cls.TURBINE_PRESETS.items()}
    
    @classmethod
    def get_power_curve(cls, turbine_id: str) -> Optional[list]:
        """
        Get power curve points for turbine
        
        Args:
            turbine_id: Turbine identifier
            
        Returns:
            List of (wind_speed, power) tuples or None
        """
        preset = cls.get_preset(turbine_id)
        if preset:
            return preset.get('power_curve_points', [])
        return None
    
    @classmethod
    def create_custom(cls, name: str, rated_power: float, rotor_diameter: float,
                     hub_height: float, cut_in: float, rated_speed: float,
                     cutout: float) -> Dict[str, Any]:
        """
        Create custom turbine specification
        
        Args:
            name: Turbine name
            rated_power: Rated power in MW
            rotor_diameter: Rotor diameter in m
            hub_height: Hub height in m
            cut_in: Cut-in wind speed in m/s
            rated_speed: Rated wind speed in m/s
            cutout: Cut-out wind speed in m/s
            
        Returns:
            Custom turbine specification dictionary
        """
        return {
            'name': name,
            'manufacturer': 'Custom',
            'rated_power': rated_power,
            'rotor_diameter': rotor_diameter,
            'hub_height': hub_height,
            'cut_in': cut_in,
            'rated_speed': rated_speed,
            'cutout': cutout,
            'power_curve_points': []  # Will be computed
        }
