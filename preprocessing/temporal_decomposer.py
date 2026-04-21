
"""
preprocessing/temporal_decomposer.py
Wavelet and temporal decomposition of time series
"""

from typing import List, Tuple, Dict, Any
import math
from utils.logger import logger

class TemporalDecomposer:
    """Decomposes time series into trend, seasonal, and residual components"""
    
    @staticmethod
    def moving_average_decomposition(values: List[float],
                                    window_size: int = 24) -> Dict[str, List[float]]:
        """
        Decompose using moving average (MA)
        
        Args:
            values: Time series values
            window_size: Window size for MA
            
        Returns:
            Dict with trend, seasonal, residual components
        """
        try:
            if len(values) < window_size:
                logger.warning(f"Series too short ({len(values)}) for window size {window_size}")
                return {'trend': values, 'seasonal': [0]*len(values), 'residual': [0]*len(values)}
            
            # Calculate trend using centered moving average
            trend = []
            for i in range(len(values)):
                start = max(0, i - window_size // 2)
                end = min(len(values), i + window_size // 2 + 1)
                trend.append(sum(values[start:end]) / (end - start))
            
            # Calculate detrended series
            detrended = [values[i] - trend[i] for i in range(len(values))]
            
            # Estimate seasonal component (repeating pattern)
            seasonal = [0] * len(values)
            for period in range(window_size):
                period_values = [detrended[i] for i in range(period, len(detrended), window_size)]
                if period_values:
                    avg_seasonal = sum(period_values) / len(period_values)
                    for i in range(period, len(values), window_size):
                        seasonal[i] = avg_seasonal
            
            # Residual
            residual = [values[i] - trend[i] - seasonal[i] for i in range(len(values))]
            
            logger.info(f"Decomposed {len(values)} points with window {window_size}")
            
            return {
                'trend': trend,
                'seasonal': seasonal,
                'residual': residual
            }
            
        except Exception as e:
            logger.error(f"Error in MA decomposition: {str(e)}")
            return {'trend': values, 'seasonal': [0]*len(values), 'residual': [0]*len(values)}
    
    @staticmethod
    def wavelet_decomposition(values: List[float], level: int = 1) -> Dict[str, Any]:
        """
        Simple Haar wavelet decomposition
        
        Args:
            values: Time series values
            level: Decomposition level
            
        Returns:
            Dict with approximation and detail coefficients
        """
        try:
            if len(values) < 2:
                return {'approx': values, 'detail': [0]*len(values)}
            
            # Haar wavelet decomposition
            approx = values.copy()
            details = []
            
            for lv in range(level):
                if len(approx) < 2:
                    break
                
                # Calculate approximation and detail coefficients
                new_approx = []
                new_detail = []
                
                for i in range(0, len(approx) - 1, 2):
                    avg = (approx[i] + approx[i + 1]) / 2
                    diff = (approx[i] - approx[i + 1]) / 2
                    new_approx.append(avg)
                    new_detail.append(diff)
                
                # Handle odd length
                if len(approx) % 2 == 1:
                    new_approx.append(approx[-1])
                
                details.append(new_detail)
                approx = new_approx
            
            logger.info(f"Wavelet decomposed {len(values)} points to level {level}")
            
            return {
                'approximation': approx,
                'details': details,
                'level': level
            }
            
        except Exception as e:
            logger.error(f"Error in wavelet decomposition: {str(e)}")
            return {'approximation': values, 'details': [], 'level': 0}
    
    @staticmethod
    def multiscale_decomposition(values: List[float], scales: List[int] = None) -> Dict[str, List[List[float]]]:
        """
        Decompose at multiple scales
        
        Args:
            values: Time series values
            scales: List of scales to decompose at
            
        Returns:
            Dict with decompositions at each scale
        """
        try:
            if scales is None:
                scales = [6, 12, 24]  # 6h, 12h, 24h for hourly wind data
            
            decompositions = {}
            
            for scale in scales:
                if scale >= len(values):
                    continue
                
                # Moving average at this scale
                smoothed = []
                for i in range(len(values)):
                    start = max(0, i - scale // 2)
                    end = min(len(values), i + scale // 2 + 1)
                    smoothed.append(sum(values[start:end]) / (end - start))
                
                # Residual
                residual = [values[i] - smoothed[i] for i in range(len(values))]
                
                decompositions[f'scale_{scale}'] = {
                    'smoothed': smoothed,
                    'residual': residual
                }
            
            logger.info(f"Multiscale decomposition at {len(decompositions)} scales")
            
            return decompositions
            
        except Exception as e:
            logger.error(f"Error in multiscale decomposition: {str(e)}")
            return {}
    
    @staticmethod
    def extract_trend(values: List[float], order: int = 1) -> List[float]:
        """
        Extract trend using polynomial fitting
        
        Args:
            values: Time series values
            order: Polynomial order (1=linear, 2=quadratic)
            
        Returns:
            Trend component
        """
        try:
            if len(values) < 2:
                return values
            
            # Simple linear detrending
            if order == 1:
                n = len(values)
                x = list(range(n))
                
                # Calculate slope and intercept
                x_mean = sum(x) / n
                y_mean = sum(values) / n
                
                numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
                denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
                
                if denominator == 0:
                    return [y_mean] * n
                
                slope = numerator / denominator
                intercept = y_mean - slope * x_mean
                
                trend = [slope * xi + intercept for xi in x]
            else:
                # Higher order would require polynomial fitting
                trend = values.copy()
            
            return trend
            
        except Exception as e:
            logger.error(f"Error extracting trend: {str(e)}")
            return values
    
    @staticmethod
    def extract_seasonality(values: List[float], period: int = 24) -> List[float]:
        """
        Extract seasonal component
        
        Args:
            values: Time series values
            period: Seasonal period
            
        Returns:
            Seasonal component
        """
        try:
            if len(values) < period:
                return [0] * len(values)
            
            # Calculate average seasonal pattern
            seasonal_pattern = [0] * period
            counts = [0] * period
            
            for i, val in enumerate(values):
                seasonal_idx = i % period
                seasonal_pattern[seasonal_idx] += val
                counts[seasonal_idx] += 1
            
            # Average
            seasonal_pattern = [
                seasonal_pattern[i] / counts[i] if counts[i] > 0 else 0
                for i in range(period)
            ]
            
            # Replicate to full length
            seasonal = [seasonal_pattern[i % period] for i in range(len(values))]
            
            return seasonal
            
        except Exception as e:
            logger.error(f"Error extracting seasonality: {str(e)}")
            return [0] * len(values)
    
    @staticmethod
    def residual_series(values: List[float], trend: List[float], seasonal: List[float]) -> List[float]:
        """
        Calculate residual series (error component)
        
        Args:
            values: Original values
            trend: Trend component
            seasonal: Seasonal component
            
        Returns:
            Residual component
        """
        try:
            if len(values) != len(trend) or len(values) != len(seasonal):
                logger.warning("Component lengths don't match")
                return [0] * len(values)
            
            residual = [
                values[i] - trend[i] - seasonal[i]
                for i in range(len(values))
            ]
            
            return residual
            
        except Exception as e:
            logger.error(f"Error calculating residuals: {str(e)}")
            return [0] * len(values)
