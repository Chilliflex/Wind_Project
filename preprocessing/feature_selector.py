
"""
preprocessing/feature_selector.py
Feature selection for model improvement
"""

from typing import List, Dict, Any, Tuple
import statistics
from utils.logger import logger

class FeatureSelector:
    """Selects important features using various methods"""
    
    @staticmethod
    def correlation_based_selection(data: List[Dict[str, float]], 
                                   target: List[float],
                                   threshold: float = 0.3) -> List[str]:
        """
        Select features based on correlation with target
        
        Args:
            data: List of feature dictionaries
            target: Target values
            threshold: Correlation threshold
            
        Returns:
            List of selected feature names
        """
        try:
            if not data or len(data) != len(target):
                logger.warning("Invalid data for correlation selection")
                return list(data[0].keys()) if data else []
            
            feature_names = list(data[0].keys())
            selected = []
            
            for feature in feature_names:
                values = [record.get(feature, 0.0) for record in data]
                
                # Calculate correlation
                correlation = FeatureSelector._calculate_correlation(values, target)
                
                if abs(correlation) >= threshold:
                    selected.append(feature)
            
            logger.info(f"Selected {len(selected)} features via correlation: {selected}")
            return selected
            
        except Exception as e:
            logger.error(f"Error in correlation selection: {str(e)}")
            return list(data[0].keys()) if data else []
    
    @staticmethod
    def variance_based_selection(data: List[Dict[str, float]],
                                threshold: float = 0.01) -> List[str]:
        """
        Select features with high variance
        
        Args:
            data: List of feature dictionaries
            threshold: Variance threshold
            
        Returns:
            List of selected feature names
        """
        try:
            if not data:
                return []
            
            feature_names = list(data[0].keys())
            selected = []
            
            for feature in feature_names:
                values = [record.get(feature, 0.0) for record in data]
                
                # Calculate variance
                variance = FeatureSelector._calculate_variance(values)
                
                if variance >= threshold:
                    selected.append(feature)
            
            logger.info(f"Selected {len(selected)} features via variance: {selected}")
            return selected
            
        except Exception as e:
            logger.error(f"Error in variance selection: {str(e)}")
            return list(data[0].keys()) if data else []
    
    @staticmethod
    def mutual_information_selection(data: List[Dict[str, float]],
                                    target: List[float],
                                    threshold: float = 0.1,
                                    n_bins: int = 10) -> List[str]:
        """
        Select features based on mutual information with target
        
        Args:
            data: List of feature dictionaries
            target: Target values
            threshold: MI threshold
            n_bins: Number of bins for discretization
            
        Returns:
            List of selected feature names
        """
        try:
            if not data or len(data) != len(target):
                return list(data[0].keys()) if data else []
            
            feature_names = list(data[0].keys())
            selected = []
            
            for feature in feature_names:
                values = [record.get(feature, 0.0) for record in data]
                
                # Calculate mutual information
                mi = FeatureSelector._calculate_mutual_information(values, target, n_bins)
                
                if mi >= threshold:
                    selected.append(feature)
            
            logger.info(f"Selected {len(selected)} features via MI: {selected}")
            return selected
            
        except Exception as e:
            logger.error(f"Error in MI selection: {str(e)}")
            return list(data[0].keys()) if data else []
    
    @staticmethod
    def recursive_feature_elimination(data: List[Dict[str, float]],
                                     target: List[float],
                                     n_features: int = 5) -> List[str]:
        """
        Recursively eliminate least important features
        
        Args:
            data: List of feature dictionaries
            target: Target values
            n_features: Number of features to keep
            
        Returns:
            List of selected feature names
        """
        try:
            if not data or len(data) != len(target):
                return []
            
            current_features = list(data[0].keys())
            
            while len(current_features) > n_features:
                # Find least correlated feature
                min_correlation = float('inf')
                feature_to_remove = None
                
                for feature in current_features:
                    values = [record.get(feature, 0.0) for record in data]
                    correlation = abs(FeatureSelector._calculate_correlation(values, target))
                    
                    if correlation < min_correlation:
                        min_correlation = correlation
                        feature_to_remove = feature
                
                if feature_to_remove:
                    current_features.remove(feature_to_remove)
                else:
                    break
            
            logger.info(f"Selected {len(current_features)} features via RFE: {current_features}")
            return current_features
            
        except Exception as e:
            logger.error(f"Error in RFE: {str(e)}")
            return []
    
    @staticmethod
    def _calculate_correlation(x: List[float], y: List[float]) -> float:
        """Calculate Pearson correlation coefficient"""
        try:
            if len(x) < 2 or len(y) < 2:
                return 0.0
            
            x_mean = statistics.mean(x)
            y_mean = statistics.mean(y)
            
            numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(len(x)))
            
            x_std = statistics.stdev(x) if len(x) > 1 else 0
            y_std = statistics.stdev(y) if len(y) > 1 else 0
            
            if x_std == 0 or y_std == 0:
                return 0.0
            
            denominator = x_std * y_std * len(x)
            
            return numerator / denominator if denominator != 0 else 0.0
            
        except Exception as e:
            logger.warning(f"Error calculating correlation: {str(e)}")
            return 0.0
    
    @staticmethod
    def _calculate_variance(values: List[float]) -> float:
        """Calculate variance"""
        try:
            if len(values) < 2:
                return 0.0
            
            mean = statistics.mean(values)
            variance = sum((v - mean) ** 2 for v in values) / (len(values) - 1)
            return variance
            
        except Exception as e:
            logger.warning(f"Error calculating variance: {str(e)}")
            return 0.0
    
    @staticmethod
    def _calculate_mutual_information(x: List[float], y: List[float], n_bins: int = 10) -> float:
        """Estimate mutual information using discretization"""
        try:
            # Simple discretization
            x_min, x_max = min(x), max(x)
            y_min, y_max = min(y), max(y)
            
            x_bins = [(x_min + (x_max - x_min) * i / n_bins) for i in range(n_bins)]
            y_bins = [(y_min + (y_max - y_min) * i / n_bins) for i in range(n_bins)]
            
            # Count joint and marginal frequencies
            joint_count = {}
            x_count = {}
            y_count = {}
            
            for xi, yi in zip(x, y):
                x_bin = min(int((xi - x_min) / (x_max - x_min + 1e-10) * n_bins), n_bins - 1)
                y_bin = min(int((yi - y_min) / (y_max - y_min + 1e-10) * n_bins), n_bins - 1)
                
                joint_count[(x_bin, y_bin)] = joint_count.get((x_bin, y_bin), 0) + 1
                x_count[x_bin] = x_count.get(x_bin, 0) + 1
                y_count[y_bin] = y_count.get(y_bin, 0) + 1
            
            # Calculate MI
            n = len(x)
            mi = 0.0
            
            for (x_bin, y_bin), count in joint_count.items():
                if count > 0:
                    p_xy = count / n
                    p_x = x_count[x_bin] / n
                    p_y = y_count[y_bin] / n
                    
                    if p_x > 0 and p_y > 0:
                        mi += p_xy * (statistics.log(p_xy / (p_x * p_y))) if p_xy > 0 else 0
            
            return max(mi, 0.0)
            
        except Exception as e:
            logger.warning(f"Error calculating MI: {str(e)}")
            return 0.0
