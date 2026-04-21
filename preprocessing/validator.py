
"""
preprocessing/validator.py
Data validation and quality checks
"""

import math
from typing import List, Tuple, Dict, Any
from utils.logger import logger
from utils.constants import MISSING_VALUE_THRESHOLD, OUTLIER_ZSCORE
import statistics

class DataValidator:
    """Validates data quality"""
    
    @staticmethod
    def validate_time_series(times: List[str]) -> Tuple[bool, str]:
        """
        Validate time series continuity
        
        Args:
            times: List of ISO format timestamps
            
        Returns:
            Tuple of (is_valid, message)
        """
        try:
            if len(times) < 2:
                return True, "Time series too short"
            
            # Check format and parsing
            from datetime import datetime
            parsed_times = []
            for t in times:
                try:
                    parsed_times.append(datetime.fromisoformat(t.replace('Z', '+00:00')))
                except:
                    return False, f"Invalid timestamp format: {t}"
            
            # Check if sequential (hourly)
            for i in range(len(parsed_times) - 1):
                delta = (parsed_times[i + 1] - parsed_times[i]).total_seconds()
                # Should be 1 hour = 3600 seconds
                if abs(delta - 3600) > 60:  # Allow 1 minute tolerance
                    return False, f"Non-hourly gap at index {i}"
            
            return True, "Valid time series"
            
        except Exception as e:
            logger.warning(f"Error validating time series: {str(e)}")
            return False, str(e)
    
    @staticmethod
    def check_data_completeness(data_list: List[Dict[str, Any]],
                               required_fields: List[str]) -> Tuple[bool, float]:
        """
        Check data completeness
        
        Args:
            data_list: List of data records
            required_fields: Fields that must be present
            
        Returns:
            Tuple of (is_complete, completeness_percent)
        """
        try:
            if not data_list:
                return False, 0.0
            
            total_cells = len(data_list) * len(required_fields)
            missing_cells = 0
            
            for record in data_list:
                for field in required_fields:
                    value = record.get(field)
                    if value is None or (isinstance(value, float) and math.isnan(value)):
                        missing_cells += 1
            
            completeness = ((total_cells - missing_cells) / total_cells) * 100
            is_complete = completeness >= (100 - MISSING_VALUE_THRESHOLD * 100)
            
            return is_complete, completeness
            
        except Exception as e:
            logger.warning(f"Error checking completeness: {str(e)}")
            return False, 0.0
    
    @staticmethod
    def detect_outliers_zscore(values: List[float], threshold: float = 3.0) -> List[bool]:
        """
        Detect outliers using Z-score method
        
        Args:
            values: List of values
            threshold: Z-score threshold
            
        Returns:
            List of boolean outlier flags
        """
        try:
            # Filter out None and NaN
            valid_vals = [v for v in values if v is not None and not (isinstance(v, float) and math.isnan(v))]
            
            if len(valid_vals) < 2:
                return [False] * len(values)
            
            mean_val = statistics.mean(valid_vals)
            std_val = statistics.stdev(valid_vals)
            
            if std_val == 0:
                return [False] * len(values)
            
            outliers = []
            for v in values:
                if v is None or (isinstance(v, float) and math.isnan(v)):
                    outliers.append(False)
                else:
                    z_score = abs((v - mean_val) / std_val)
                    outliers.append(z_score > threshold)
            
            return outliers
            
        except Exception as e:
            logger.warning(f"Error detecting outliers: {str(e)}")
            return [False] * len(values)
    
    @staticmethod
    def detect_outliers_iqr(values: List[float], multiplier: float = 1.5) -> List[bool]:
        """
        Detect outliers using IQR method
        
        Args:
            values: List of values
            multiplier: IQR multiplier (1.5 for outliers, 3.0 for extremes)
            
        Returns:
            List of boolean outlier flags
        """
        try:
            # Filter valid values
            valid_vals = sorted([v for v in values if v is not None and not (isinstance(v, float) and math.isnan(v))])
            
            if len(valid_vals) < 4:
                return [False] * len(values)
            
            # Calculate quartiles
            n = len(valid_vals)
            q1_idx = n // 4
            q3_idx = 3 * n // 4
            
            q1 = valid_vals[q1_idx]
            q3 = valid_vals[q3_idx]
            iqr = q3 - q1
            
            lower_bound = q1 - multiplier * iqr
            upper_bound = q3 + multiplier * iqr
            
            outliers = []
            for v in values:
                if v is None or (isinstance(v, float) and math.isnan(v)):
                    outliers.append(False)
                else:
                    outliers.append(v < lower_bound or v > upper_bound)
            
            return outliers
            
        except Exception as e:
            logger.warning(f"Error detecting outliers with IQR: {str(e)}")
            return [False] * len(values)
    
    @staticmethod
    def validate_wind_data(wind_speeds: List[float], wind_directions: List[float]) -> Dict[str, Any]:
        """
        Comprehensive wind data validation
        
        Args:
            wind_speeds: List of wind speeds
            wind_directions: List of wind directions
            
        Returns:
            Validation report dictionary
        """
        try:
            report = {
                'valid': True,
                'issues': [],
                'wind_speed_range': (0, 0),
                'wind_direction_range': (0, 0)
            }
            
            # Check wind speeds
            valid_speeds = [v for v in wind_speeds if v is not None and not (isinstance(v, float) and math.isnan(v)) and v >= 0]
            if not valid_speeds:
                report['valid'] = False
                report['issues'].append("No valid wind speed data")
            else:
                report['wind_speed_range'] = (min(valid_speeds), max(valid_speeds))
                if max(valid_speeds) > 50:
                    report['issues'].append("Extreme wind speeds detected (>50 m/s)")
            
            # Check wind directions
            valid_dirs = [v for v in wind_directions if v is not None and not (isinstance(v, float) and math.isnan(v)) and 0 <= v <= 360]
            if not valid_dirs:
                report['valid'] = False
                report['issues'].append("No valid wind direction data")
            else:
                report['wind_direction_range'] = (min(valid_dirs), max(valid_dirs))
            
            return report
            
        except Exception as e:
            logger.error(f"Error validating wind data: {str(e)}")
            return {'valid': False, 'issues': [str(e)]}
