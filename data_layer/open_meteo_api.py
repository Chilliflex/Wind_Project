
"""
data_layer/open_meteo_api.py
Open-Meteo API integration for real-time weather data
"""

import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
from utils.logger import logger
from utils.constants import API_TIMEOUT, RETRY_ATTEMPTS
from utils.validators import InputValidator

class OpenMeteoAPI:
    """Handles Open-Meteo API interactions"""
    
    BASE_URL = "https://api.open-meteo.com/v1"
    FORECAST_ENDPOINT = "forecast"
    
    HOURLY_VARIABLES = [
        "wind_speed_10m",
        "wind_speed_80m",
        "wind_speed_120m",
        "wind_speed_180m",
        "wind_direction_10m",
        "wind_direction_80m",
        "wind_direction_120m",
        "wind_direction_180m",
        "temperature_2m",
        "relative_humidity_2m",
        "pressure_msl",
        "cloud_cover"
    ]
    
    @classmethod
    def get_forecast(cls, latitude: float, longitude: float, 
                    days: int = 7, timezone: str = "UTC") -> Optional[Dict[str, Any]]:
        """
        Fetch weather forecast from Open-Meteo API
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            days: Forecast days (1-7)
            timezone: Timezone string (default: UTC)
            
        Returns:
            Weather forecast dictionary or None on failure
        """
        # Validate inputs
        is_valid, error_msg = InputValidator.validate_coordinates(latitude, longitude)
        if not is_valid:
            logger.error(f"Invalid coordinates: {error_msg}")
            return None
        
        if days < 1 or days > 7:
            logger.error(f"Forecast days must be 1-7, got {days}")
            return None
        
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": ",".join(cls.HOURLY_VARIABLES),
            "timezone": timezone,
            "forecast_days": days,
            "forecast_hours": days * 24
        }
        
        url = f"{cls.BASE_URL}/{cls.FORECAST_ENDPOINT}"
        
        try:
            response = requests.get(url, params=params, timeout=API_TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully fetched forecast for ({latitude}, {longitude})")
            
            return data
            
        except requests.exceptions.Timeout:
            logger.error(f"API request timeout after {API_TIMEOUT} seconds")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("Connection error to Open-Meteo API")
            return None
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error: {e.response.status_code} - {e.response.text}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching forecast: {str(e)}")
            return None
    
    @classmethod
    def parse_forecast_data(cls, raw_data: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        """
        Parse raw API response into structured format
        
        Args:
            raw_data: Raw response from Open-Meteo API
            
        Returns:
            List of hourly forecast dictionaries
        """
        try:
            if not raw_data or 'hourly' not in raw_data:
                logger.error("Invalid forecast data structure")
                return None
            
            hourly_data = raw_data['hourly']
            times = hourly_data.get('time', [])
            
            if not times:
                logger.error("No time data in forecast")
                return None
            
            # Build forecast records
            forecasts = []
            
            for idx, time_str in enumerate(times):
                record = {
                    'timestamp': time_str,
                    'wind_speed_10m': hourly_data.get('wind_speed_10m', [None])[idx],
                    'wind_speed_80m': hourly_data.get('wind_speed_80m', [None])[idx],
                    'wind_speed_120m': hourly_data.get('wind_speed_120m', [None])[idx],
                    'wind_speed_180m': hourly_data.get('wind_speed_180m', [None])[idx],
                    'wind_direction_10m': hourly_data.get('wind_direction_10m', [None])[idx],
                    'wind_direction_80m': hourly_data.get('wind_direction_80m', [None])[idx],
                    'wind_direction_120m': hourly_data.get('wind_direction_120m', [None])[idx],
                    'wind_direction_180m': hourly_data.get('wind_direction_180m', [None])[idx],
                    'temperature_2m': hourly_data.get('temperature_2m', [None])[idx],
                    'relative_humidity_2m': hourly_data.get('relative_humidity_2m', [None])[idx],
                    'pressure_msl': hourly_data.get('pressure_msl', [None])[idx],
                    'cloud_cover': hourly_data.get('cloud_cover', [None])[idx]
                }
                forecasts.append(record)
            
            logger.info(f"Parsed {len(forecasts)} forecast records")
            return forecasts
            
        except KeyError as e:
            logger.error(f"Missing key in forecast data: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error parsing forecast data: {str(e)}")
            return None
    
    @classmethod
    def get_and_parse_forecast(cls, latitude: float, longitude: float,
                              days: int = 7, timezone: str = "UTC") -> Optional[List[Dict[str, Any]]]:
        """
        Fetch and parse forecast in one call
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            days: Forecast days
            timezone: Timezone string
            
        Returns:
            Parsed forecast list or None on failure
        """
        raw_data = cls.get_forecast(latitude, longitude, days, timezone)
        
        if raw_data is None:
            return None
        
        return cls.parse_forecast_data(raw_data)
    
    @classmethod
    def get_current_conditions(cls, latitude: float, longitude: float,
                              timezone: str = "UTC") -> Optional[Dict[str, Any]]:
        """
        Get current weather conditions (latest forecast point)
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            timezone: Timezone string
            
        Returns:
            Current conditions dictionary
        """
        forecast_list = cls.get_and_parse_forecast(latitude, longitude, days=1, timezone=timezone)
        
        if forecast_list and len(forecast_list) > 0:
            return forecast_list[0]  # Most recent/current conditions
        
        return None
