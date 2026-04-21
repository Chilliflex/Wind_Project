
"""
tests/test_power_curve.py
Tests for power curve calculations
"""

import unittest
from data_layer.power_curve_calculator import PowerCurveCalculator
from data_layer.turbine_specifications import TurbineSpecifications
from utils.logger import logger

class TestPowerCurveCalculator(unittest.TestCase):
    """Test cases for power curve calculations"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.turbine_specs = {
            'cut_in': 3.0,
            'rated_speed': 12.0,
            'cutout': 25.0,
            'rated_power': 2.5,
            'rotor_diameter': 96.0,
            'hub_height': 80.0
        }
    
    def test_piecewise_power_law_below_cutout(self):
        """Test power law below cut-in speed"""
        power = PowerCurveCalculator.piecewise_power_law(
            2.0, 3.0, 12.0, 25.0, 2.5
        )
        
        self.assertEqual(power, 0.0, "Power should be 0 below cut-in")
    
    def test_piecewise_power_law_rated_speed(self):
        """Test power at rated speed"""
        power = PowerCurveCalculator.piecewise_power_law(
            12.0, 3.0, 12.0, 25.0, 2.5
        )
        
        self.assertEqual(power, 2.5, "Power should be rated power at rated speed")
    
    def test_piecewise_power_law_cutout(self):
        """Test power above cut-out speed"""
        power = PowerCurveCalculator.piecewise_power_law(
            26.0, 3.0, 12.0, 25.0, 2.5
        )
        
        self.assertEqual(power, 0.0, "Power should be 0 above cut-out")
    
    def test_piecewise_power_law_partial_load(self):
        """Test power in partial load region"""
        power = PowerCurveCalculator.piecewise_power_law(
            7.5, 3.0, 12.0, 25.0, 2.5
        )
        
        self.assertGreater(power, 0.0, "Power should be positive in partial load")
        self.assertLess(power, 2.5, "Power should be less than rated")
    
    def test_cubic_interpolation(self):
        """Test cubic interpolation"""
        points = [(3.0, 0.0), (6.0, 0.5), (12.0, 2.5), (25.0, 0.0)]
        
        power = PowerCurveCalculator.cubic_interpolation(6.0, points)
        self.assertEqual(power, 0.5, "Interpolation at known point should match")
    
    def test_capacity_factor(self):
        """Test capacity factor calculation"""
        power = 1.25  # Half of rated
        rated = 2.5
        
        cf = PowerCurveCalculator.calculate_capacity_factor(power, rated)
        self.assertAlmostEqual(cf, 0.5, places=2, msg="Capacity factor should be 0.5")
    
    def test_air_density_correction(self):
        """Test air density correction"""
        wind_speed = 10.0
        air_density_high = 1.5
        air_density_std = 1.225
        
        power_high = PowerCurveCalculator.calculate_with_air_density_correction(
            wind_speed, air_density_high, 3.0, 12.0, 25.0, 2.5, 1.225
        )
        
        power_std = PowerCurveCalculator.calculate_with_air_density_correction(
            wind_speed, air_density_std, 3.0, 12.0, 25.0, 2.5, 1.225
        )
        
        # Higher air density should give higher power
        self.assertGreater(power_high, power_std, 
                          "Higher air density should increase power")
    
    def test_power_curve_point_generation(self):
        """Test power curve point generation"""
        points = PowerCurveCalculator.estimate_power_curve_points(
            3.0, 12.0, 25.0, 2.5, num_points=10
        )
        
        self.assertEqual(len(points), 10, "Should generate 10 points")
        self.assertEqual(points[0][1], 0.0, "Power at 0 m/s should be 0")
    
    def test_calculate_power_negative_wind(self):
        """Test power calculation with negative wind speed"""
        power = PowerCurveCalculator.calculate_power(
            -5.0, self.turbine_specs, 1.225
        )
        
        self.assertGreaterEqual(power, 0.0, "Power should not be negative")


class TestTurbineSpecifications(unittest.TestCase):
    """Test cases for turbine specifications"""
    
    def test_siemens_preset(self):
        """Test Siemens turbine preset"""
        specs = TurbineSpecifications.get_preset('siemens_sg_25_70')
        
        self.assertIsNotNone(specs, "Should load Siemens preset")
        self.assertEqual(specs['rated_power'], 2.5, "Should have correct rated power")
    
    def test_list_presets(self):
        """Test listing available presets"""
        presets = TurbineSpecifications.list_presets()
        
        self.assertGreater(len(presets), 0, "Should have at least one preset")
        self.assertIn('siemens_sg_25_70', presets, "Should include Siemens model")
    
    def test_get_power_curve(self):
        """Test getting power curve points"""
        curve = TurbineSpecifications.get_power_curve('siemens_sg_25_70')
        
        self.assertIsNotNone(curve, "Should return power curve points")
        self.assertGreater(len(curve), 0, "Should have power curve points")
    
    def test_custom_turbine(self):
        """Test creating custom turbine"""
        specs = TurbineSpecifications.create_custom(
            'Test Turbine', 1.5, 50.0, 60.0, 3.0, 11.0, 24.0
        )
        
        self.assertEqual(specs['name'], 'Test Turbine')
        self.assertEqual(specs['rated_power'], 1.5)
        self.assertEqual(specs['manufacturer'], 'Custom')


if __name__ == '__main__':
    unittest.main()
