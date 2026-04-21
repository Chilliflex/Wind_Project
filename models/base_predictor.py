
"""
models/base_predictor.py
Abstract base classes for predictors
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from utils.logger import logger

class BasePredictor(ABC):
    """Abstract base class for all predictors"""
    
    def __init__(self, name: str):
        """
        Initialize base predictor
        
        Args:
            name: Predictor name
        """
        self.name = name
        self.is_fitted = False
        logger.info(f"Initialized {self.__class__.__name__}: {name}")
    
    @abstractmethod
    def fit(self, X: List[Dict[str, float]], y: List[float]) -> None:
        """
        Fit predictor to data (if applicable)
        
        Args:
            X: Input features
            y: Target values
        """
        pass
    
    @abstractmethod
    def predict(self, X: List[Dict[str, float]]) -> List[float]:
        """
        Make predictions
        
        Args:
            X: Input features
            
        Returns:
            Predicted values
        """
        pass
    
    @abstractmethod
    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance scores
        
        Returns:
            Dictionary of feature names to importance scores
        """
        pass
    
    def reset(self) -> None:
        """Reset predictor to unfit state"""
        self.is_fitted = False
        logger.info(f"Reset {self.name}")


class EnsembleBase(ABC):
    """Abstract base class for ensemble methods"""
    
    def __init__(self, name: str, n_models: int = 3):
        """
        Initialize ensemble base
        
        Args:
            name: Ensemble name
            n_models: Number of models in ensemble
        """
        self.name = name
        self.n_models = n_models
        self.models = []
        self.weights = None
        logger.info(f"Initialized {self.__class__.__name__}: {name} with {n_models} models")
    
    @abstractmethod
    def add_model(self, model: BasePred ictor) -> None:
        """
        Add model to ensemble
        
        Args:
            model: Predictor model
        """
        pass
    
    @abstractmethod
    def predict(self, X: List[Dict[str, float]]) -> List[float]:
        """
        Make ensemble predictions
        
        Args:
            X: Input features
            
        Returns:
            Ensemble predictions
        """
        pass
    
    def get_model_count(self) -> int:
        """Get number of models in ensemble"""
        return len(self.models)


class ErrorCorrectionBase(ABC):
    """Abstract base class for error correction"""
    
    def __init__(self, name: str):
        """
        Initialize error correction base
        
        Args:
            name: Correction method name
        """
        self.name = name
        self.baseline_errors = None
        logger.info(f"Initialized {self.__class__.__name__}: {name}")
    
    @abstractmethod
    def fit_errors(self, predictions: List[float], actuals: List[float]) -> None:
        """
        Fit error distribution
        
        Args:
            predictions: Model predictions
            actuals: Actual values
        """
        pass
    
    @abstractmethod
    def correct(self, predictions: List[float]) -> List[float]:
        """
        Apply error correction to predictions
        
        Args:
            predictions: Raw predictions
            
        Returns:
            Corrected predictions
        """
        pass
    
    def get_error_stats(self) -> Dict[str, float]:
        """Get error statistics"""
        if self.baseline_errors is None:
            return {}
        
        import statistics
        return {
            'mean_error': statistics.mean(self.baseline_errors),
            'stdev_error': statistics.stdev(self.baseline_errors) if len(self.baseline_errors) > 1 else 0,
            'min_error': min(self.baseline_errors),
            'max_error': max(self.baseline_errors)
        }
