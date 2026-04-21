
"""
preprocessing/data_transformer.py
Data normalization and transformation
"""

import math
from typing import List, Dict, Any
import statistics
from utils.logger import logger
from utils.constants import FEATURE_MEAN, FEATURE_STD

class DataTransformer:
    """Handles data transformation and normalization"""
    
    @staticmethod
    def handle_missing_values(values: List[float], method: str = 'interpolation') -> List[float]:
        """
        Handle missing values in time series
        
        Args:
            values: List of values with potential None/NaN
            method: 'interpolation', 'forward_fill', or 'mean'
            
        Returns:
            List with missing values handled
        """
        try:
            result = values.copy()
            
            if method == 'interpolation':
                for i in range(len(result)):
                    if result[i] is None or (isinstance(result[i], float) and math.isnan(result[i])):
                        # Find previous and next valid values
                        prev_val = None
                        next_val = None
                        
                        for j in range(i - 1, -1, -1):
                            if result[j] is not None and not (isinstance(result[j], float) and math.isnan(result[j])):
                                prev_val = result[j]
                                break
                        
                        for j in range(i + 1, len(result)):
                            if result[j] is not None and not (isinstance(result[j], float) and math.isnan(result[j])):
                                next_val = result[j]
                                break
                        
                        # Interpolate
                        if prev_val is not None and next_val is not None:
                            result[i] = (prev_val + next_val) / 2
                        elif prev_val is not None:
                            result[i] = prev_val
                        elif next_val is not None:
                            result[i] = next_val
                        else:
                            result[i] = 0.0
            
            elif method == 'forward_fill':
                last_valid = None
                for i in range(len(result)):
                    if result[i] is not None and not (isinstance(result[i], float) and math.isnan(result[i])):
                        last_valid = result[i]
                    elif last_valid is not None:
                        result[i] = last_valid
                    else:
                        result[i] = 0.0
            
            elif method == 'mean':
                valid_vals = [v for v in result if v is not None and not (isinstance(v, float) and math.isnan(v))]
                mean_val = statistics.mean(valid_vals) if valid_vals else 0.0
                
                for i in range(len(result)):
                    if result[i] is None or (isinstance(result[i], float) and math.isnan(result[i])):
                        result[i] = mean_val
            
            return result
            
        except Exception as e:
            logger.error(f"Error handling missing values: {str(e)}")
            return values
    
    @staticmethod
    def standardize(values: List[float], mean: float = None, std: float = None) -> List[float]:
        """
        Standardize values to zero mean and unit variance
        
        Args:
            values: List of values
            mean: Mean (calculated if None)
            std: Standard deviation (calculated if None)
            
        Returns:
            Standardized values
        """
        try:
            if mean is None:
                mean = statistics.mean(values)
            if std is None:
                std = statistics.stdev(values) if len(values) > 1 else 1.0
            
            if std == 0:
                std = 1.0
            
            return [(v - mean) / std for v in values]
            
        except Exception as e:
            logger.warning(f"Error standardizing: {str(e)}")
            return values
    
    @staticmethod
    def normalize(values: List[float], min_val: float = None, max_val: float = None) -> List[float]:
        """
        Normalize values to [0, 1] range
        
        Args:
            values: List of values
            min_val: Minimum value (calculated if None)
            max_val: Maximum value (calculated if None)
            
        Returns:
            Normalized values [0, 1]
        """
        try:
            if min_val is None:
                min_val = min(values)
            if max_val is None:
                max_val = max(values)
            
            range_val = max_val - min_val
            if range_val == 0:
                return [0.0] * len(values)
            
            return [(v - min_val) / range_val for v in values]
            
        except Exception as e:
            logger.warning(f"Error normalizing: {str(e)}")
            return values
    
    @staticmethod
    def inverse_standardize(values: List[float], mean: float, std: float) -> List[float]:
        """
        Reverse standardization transformation
        
        Args:
            values: Standardized values
            mean: Original mean
            std: Original standard deviation
            
        Returns:
            Original scale values
        """
        try:
            return [v * std + mean for v in values]
        except Exception as e:
            logger.warning(f"Error inverse standardizing: {str(e)}")
            return values
    
    @staticmethod
    def inverse_normalize(values: List[float], min_val: float, max_val: float) -> List[float]:
        """
        Reverse normalization transformation
        
        Args:
            values: Normalized values [0, 1]
            min_val: Original minimum
            max_val: Original maximum
            
        Returns:
            Original scale values
        """
        try:
            range_val = max_val - min_val
            return [v * range_val + min_val for v in values]
        except Exception as e:
            logger.warning(f"Error inverse normalizing: {str(e)}")
            return values
