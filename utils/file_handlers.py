
"""
utils/file_handlers.py
File I/O operations for CSV export and data management
"""

import csv
from datetime import datetime
from typing import List, Dict, Any
import os
from utils.logger import logger

class CSVExporter:
    """Handles CSV export functionality"""
    
    @staticmethod
    def export_forecast(forecast_data: List[Dict[str, Any]], 
                       output_filename: str = None) -> str:
        """
        Export forecast data to CSV format
        
        Args:
            forecast_data: List of forecast dictionaries
            output_filename: Custom filename (optional)
            
        Returns:
            Path to exported CSV file
        """
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"wind_forecast_{timestamp}.csv"
        
        try:
            # Ensure output directory exists
            os.makedirs('output', exist_ok=True)
            filepath = os.path.join('output', output_filename)
            
            if not forecast_data:
                logger.warning("No forecast data to export")
                return filepath
            
            # Get fieldnames from first entry
            fieldnames = list(forecast_data[0].keys())
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(forecast_data)
            
            logger.info(f"Forecast exported successfully to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error exporting forecast: {str(e)}")
            raise
    
    @staticmethod
    def export_with_metadata(forecast_data: List[Dict[str, Any]], 
                            metadata: Dict[str, Any],
                            output_filename: str = None) -> str:
        """
        Export forecast with metadata header
        
        Args:
            forecast_data: List of forecast dictionaries
            metadata: Metadata dictionary
            output_filename: Custom filename (optional)
            
        Returns:
            Path to exported CSV file
        """
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"wind_forecast_detailed_{timestamp}.csv"
        
        try:
            os.makedirs('output', exist_ok=True)
            filepath = os.path.join('output', output_filename)
            
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write metadata header
                writer.writerow(['# WIND ENERGY FORECAST REPORT'])
                writer.writerow([f'# Generated: {datetime.now().isoformat()}'])
                writer.writerow([f'# Location: {metadata.get("latitude")}, {metadata.get("longitude")}'])
                writer.writerow([f'# Turbine: {metadata.get("turbine_name", "Custom")}'])
                writer.writerow([f'# Rated Power: {metadata.get("rated_power")} MW'])
                writer.writerow([f'# Hub Height: {metadata.get("hub_height")} m'])
                writer.writerow([])  # Blank line
                
                if forecast_data:
                    fieldnames = list(forecast_data[0].keys())
                    
                    # Write header
                    writer.writerow(fieldnames)
                    
                    # Write data
                    for row in forecast_data:
                        writer.writerow([row.get(field, '') for field in fieldnames])
            
            logger.info(f"Detailed forecast exported to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error exporting detailed forecast: {str(e)}")
            raise
    
    @staticmethod
    def format_forecast_row(timestamp: str, 
                           wind_speed: float, 
                           wind_direction: float,
                           predicted_power: float,
                           confidence_lower: float,
                           confidence_upper: float,
                           additional_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Format single forecast row for CSV export
        
        Args:
            timestamp: ISO format timestamp
            wind_speed: Wind speed in m/s
            wind_direction: Direction in degrees
            predicted_power: Predicted power in MW
            confidence_lower: Lower confidence bound
            confidence_upper: Upper confidence bound
            additional_data: Extra fields
            
        Returns:
            Formatted dictionary for CSV
        """
        row = {
            'timestamp': timestamp,
            'wind_speed_ms': round(wind_speed, 3),
            'wind_direction_deg': round(wind_direction, 1),
            'predicted_power_mw': round(predicted_power, 3),
            'confidence_lower_mw': round(confidence_lower, 3),
            'confidence_upper_mw': round(confidence_upper, 3),
            'confidence_level_percent': 95
        }
        
        if additional_data:
            row.update(additional_data)
        
        return row
