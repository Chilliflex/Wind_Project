
"""
models/ensemble_forecaster.py
Ensemble forecasting methods combining multiple prediction approaches
"""

from typing import List, Dict, Any, Optional
import statistics
from models.base_predictor import EnsembleBase, BasePredictor
from utils.logger import logger

class WeightedEnsemble(EnsembleBase):
    """Weighted ensemble of multiple predictors"""
    
    def __init__(self, name: str = "WeightedEnsemble", n_models: int = 3):
        """
        Initialize weighted ensemble
        
        Args:
            name: Ensemble name
            n_models: Number of models
        """
        super().__init__(name, n_models)
        self.weights = None
    
    def add_model(self, model: BasePred ictor, weight: Optional[float] = None) -> None:
        """
        Add model to ensemble with optional weight
        
        Args:
            model: Predictor model
            weight: Model weight (auto-normalized if not provided)
        """
        self.models.append(model)
        
        if self.weights is None:
            self.weights = []
        
        if weight is None:
            # Equal weight by default
            weight = 1.0 / len(self.models)
        
        self.weights.append(weight)
        
        # Normalize weights
        self._normalize_weights()
        
        logger.info(f"Added model {model.name} to ensemble with weight {weight:.3f}")
    
    def _normalize_weights(self) -> None:
        """Normalize weights to sum to 1.0"""
        if self.weights is None or len(self.weights) == 0:
            return
        
        total = sum(self.weights)
        if total > 0:
            self.weights = [w / total for w in self.weights]
    
    def predict(self, X: List[Dict[str, float]]) -> List[float]:
        """
        Make weighted ensemble predictions
        
        Args:
            X: Input features
            
        Returns:
            Ensemble predictions
        """
        if len(self.models) == 0:
            logger.error("No models in ensemble")
            return [0.0] * len(X)
        
        try:
            # Get predictions from all models
            all_predictions = []
            for model in self.models:
                preds = model.predict(X)
                all_predictions.append(preds)
            
            # Calculate weighted average
            ensemble_preds = []
            for i in range(len(X)):
                weighted_pred = sum(
                    all_predictions[j][i] * self.weights[j]
                    for j in range(len(self.models))
                )
                ensemble_preds.append(weighted_pred)
            
            logger.info(f"Generated ensemble predictions for {len(X)} samples")
            return ensemble_preds
            
        except Exception as e:
            logger.error(f"Error in ensemble prediction: {str(e)}")
            return [0.0] * len(X)
    
    def set_weights(self, weights: List[float]) -> None:
        """
        Set custom weights for models
        
        Args:
            weights: List of weights for each model
        """
        if len(weights) != len(self.models):
            logger.warning(f"Weight count {len(weights)} != model count {len(self.models)}")
            return
        
        self.weights = weights
        self._normalize_weights()
        logger.info(f"Updated ensemble weights: {self.weights}")


class AveragingEnsemble(EnsembleBase):
    """Simple averaging ensemble"""
    
    def __init__(self, name: str = "AveragingEnsemble"):
        """Initialize averaging ensemble"""
        super().__init__(name, n_models=0)
    
    def add_model(self, model: BasePred ictor) -> None:
        """Add model to ensemble"""
        self.models.append(model)
    
    def predict(self, X: List[Dict[str, float]]) -> List[float]:
        """
        Make averaging ensemble predictions
        
        Args:
            X: Input features
            
        Returns:
            Averaged predictions
        """
        if len(self.models) == 0:
            return [0.0] * len(X)
        
        try:
            # Get predictions from all models
            all_predictions = []
            for model in self.models:
                preds = model.predict(X)
                all_predictions.append(preds)
            
            # Calculate simple average
            ensemble_preds = []
            for i in range(len(X)):
                avg_pred = statistics.mean([all_predictions[j][i] for j in range(len(self.models))])
                ensemble_preds.append(avg_pred)
            
            return ensemble_preds
            
        except Exception as e:
            logger.error(f"Error in averaging ensemble: {str(e)}")
            return [0.0] * len(X)


class MedianEnsemble(EnsembleBase):
    """Median ensemble (robust to outliers)"""
    
    def __init__(self, name: str = "MedianEnsemble"):
        """Initialize median ensemble"""
        super().__init__(name, n_models=0)
    
    def add_model(self, model: BasePred ictor) -> None:
        """Add model to ensemble"""
        self.models.append(model)
    
    def predict(self, X: List[Dict[str, float]]) -> List[float]:
        """
        Make median ensemble predictions
        
        Args:
            X: Input features
            
        Returns:
            Median predictions
        """
        if len(self.models) == 0:
            return [0.0] * len(X)
        
        try:
            # Get predictions from all models
            all_predictions = []
            for model in self.models:
                preds = model.predict(X)
                all_predictions.append(preds)
            
            # Calculate median
            ensemble_preds = []
            for i in range(len(X)):
                predictions_at_i = [all_predictions[j][i] for j in range(len(self.models))]
                median_pred = statistics.median(predictions_at_i)
                ensemble_preds.append(median_pred)
            
            return ensemble_preds
            
        except Exception as e:
            logger.error(f"Error in median ensemble: {str(e)}")
            return [0.0] * len(X)


class BoostingEnsemble(EnsembleBase):
    """Boosting ensemble with adaptive weights based on performance"""
    
    def __init__(self, name: str = "BoostingEnsemble"):
        """Initialize boosting ensemble"""
        super().__init__(name, n_models=0)
        self.model_errors = []
    
    def add_model(self, model: BasePred ictor) -> None:
        """Add model to ensemble"""
        self.models.append(model)
        self.model_errors.append(0.0)
    
    def fit_model_errors(self, predictions: List[List[float]], actuals: List[float]) -> None:
        """
        Fit model errors for boosting
        
        Args:
            predictions: List of predictions from each model
            actuals: Actual values
        """
        try:
            self.model_errors = []
            for model_preds in predictions:
                # Calculate MAE
                errors = [abs(model_preds[i] - actuals[i]) for i in range(len(actuals))]
                mae = statistics.mean(errors) if errors else 0.0
                self.model_errors.append(mae)
            
            # Convert errors to weights (lower error = higher weight)
            if max(self.model_errors) > 0:
                max_error = max(self.model_errors)
                self.weights = [1.0 - (e / max_error) for e in self.model_errors]
            else:
                self.weights = [1.0 / len(self.models)] * len(self.models)
            
            # Normalize
            total = sum(self.weights)
            if total > 0:
                self.weights = [w / total for w in self.weights]
            
            logger.info(f"Fitted boosting weights: {self.weights}")
            
        except Exception as e:
            logger.error(f"Error fitting model errors: {str(e)}")
    
    def predict(self, X: List[Dict[str, float]]) -> List[float]:
        """
        Make boosting ensemble predictions
        
        Args:
            X: Input features
            
        Returns:
            Boosted predictions
        """
        if len(self.models) == 0:
            return [0.0] * len(X)
        
        if self.weights is None:
            # Equal weights if not fitted
            self.weights = [1.0 / len(self.models)] * len(self.models)
        
        try:
            # Get predictions from all models
            all_predictions = []
            for model in self.models:
                preds = model.predict(X)
                all_predictions.append(preds)
            
            # Calculate weighted average with boosting weights
            ensemble_preds = []
            for i in range(len(X)):
                weighted_pred = sum(
                    all_predictions[j][i] * self.weights[j]
                    for j in range(len(self.models))
                )
                ensemble_preds.append(weighted_pred)
            
            return ensemble_preds
            
        except Exception as e:
            logger.error(f"Error in boosting prediction: {str(e)}")
            return [0.0] * len(X)
