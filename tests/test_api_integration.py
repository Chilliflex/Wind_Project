
"""
tests/test_api_integration.py
Tests for Open-Meteo API integration
"""

import unittest
from typing import List, Dict, Any
from data_layer.open_meteo_api import OpenMeteoAPI
from utils.validators import InputValidator
from utils.logger import logger

class TestOpenMeteoAPI(unittest.TestCase):
    """Test cases for Open-Meteo API"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.latitude = 51.5074
        self.longitude = -0.1278
        self.days = 1
        self.timezone = "UTC"
    
    def test_valid_coordinates(self):
        """Test with valid coordinates"""
        result = OpenMeteoAPI.get_forecast(
            self.latitude, self.longitude, self.days, self.timezone
        )
        
        self.assertIsNotNone(result, "Forecast should not be None")
        self.assertIn('hourly', result, "Response should contain 'hourly'")
    
    def test_invalid_latitude(self):
        """Test with invalid latitude"""
        is_valid, msg = InputValidator.validate_coordinates(91.0, self.longitude)
        self.assertFalse(is_valid, "Latitude 91 should be invalid")
    
    def test_invalid_longitude(self):
        """Test with invalid longitude"""
        is_valid, msg = InputValidator.validate_coordinates(self.latitude, 181.0)
        self.assertFalse(is_valid, "Longitude 181 should be invalid")
    
    def test_forecast_data_parsing(self):
        """Test parsing forecast data"""
        raw_data = OpenMeteoAPI.get_forecast(
            self.latitude, self.longitude, 1, self.timezone
        )
        
        if raw_data is not None:
            parsed = OpenMeteoAPI.parse_forecast_data(raw_data)
            
            self.assertIsNotNone(parsed, "Parsed data should not be None")
            self.assertGreater(len(parsed), 0, "Should have at least one record")
            self.assertIn('wind_speed_10m', parsed[0], "Should have wind_speed_10m")
    
    def test_forecast_hours(self):
        """Test correct number of forecast hours"""
        forecast = OpenMeteoAPI.get_and_parse_forecast(
            self.latitude, self.longitude, 1, self.timezone
        )
        
        if forecast is not None:
            # 1 day = 24 hours
            self.assertEqual(len(forecast), 24, "Should have 24 hourly records for 1 day")
    
    def test_temperature_range(self):
        """Test temperature values are reasonable"""
        forecast = OpenMeteoAPI.get_and_parse_forecast(
            self.latitude, self.longitude, 1, self.timezone
        )
        
        if forecast is not None:
            for record in forecast:
                temp = record.get('temperature_2m')
                if temp is not None:
                    # Temperature should be between -50°C and 50°C
                    self.assertGreater(temp, -50, "Temperature too low")
                    self.assertLess(temp, 50, "Temperature too high")


class TestAPIErrorHandling(unittest.TestCase):
    """Test error handling in API"""
    
    def test_network_error_handling(self):
        """Test handling of network errors"""
        # This would require mocking requests library
        # Placeholder for network error test
        pass
    
    def test_timeout_handling(self):
        """Test handling of API timeout"""
        # This would require mocking requests library
        # Placeholder for timeout test
        pass
    
    def test_invalid_response_handling(self):
        """Test handling of invalid API response"""
        # This would require mocking requests library
        # Placeholder for invalid response test
        pass


if __name__ == '__main__':
    unittest.main()
