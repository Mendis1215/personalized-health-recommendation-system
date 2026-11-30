"""
Prediction Module for Personalized Health Recommendation System.

This module loads the trained preprocessing pipeline and final machine learning
models, accepts patient health data, and outputs predictions for the five health
risk scores.
"""

from typing import Union, Dict, List, Any, Optional
import os
import joblib
import numpy as np
import pandas as pd

from .feature_engineering import (
    create_engineered_features,
    RAW_FEATURE_COLUMNS,
    ALL_FEATURE_COLUMNS
)

# Target variables predicted by the system
TARGET_COLUMNS = [
    "diabetes_risk_score",
    "hypertension_risk_score",
    "heart_disease_risk_score",
    "obesity_risk_score",
    "cholesterol_risk_score"
]

# Human-readable labels for targets
TARGET_LABELS = {
    "diabetes_risk_score": "Diabetes Risk Score",
    "hypertension_risk_score": "Hypertension Risk Score",
    "heart_disease_risk_score": "Heart Disease Risk Score",
    "obesity_risk_score": "Obesity Risk Score",
    "cholesterol_risk_score": "Cholesterol Risk Score"
}


def _resolve_models_dir(models_dir: Optional[str] = None) -> str:
    """Find the path to the models directory."""
    if models_dir and os.path.isdir(models_dir):
        return os.path.abspath(models_dir)

    # 1. Check relative to this module file (src/ -> ../models)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidate = os.path.join(base_dir, "models")
    if os.path.isdir(candidate):
        return candidate

    # 2. Check current working directory
    candidate = os.path.join(os.getcwd(), "models")
    if os.path.isdir(candidate):
        return candidate

    raise FileNotFoundError(
        f"Could not locate the 'models' directory. Please specify models_dir explicitly."
    )


class HealthRiskPredictor:
    """
    Inference engine for predicting health risk scores from patient health metrics.
    """

    def __init__(self, models_dir: Optional[str] = None):
        """
        Initialize the predictor by loading the preprocessing pipeline and trained models.

        Parameters
        ----------
        models_dir : str, optional
            Path to the directory containing model artifacts.
        """
        self.models_dir = _resolve_models_dir(models_dir)
        self.final_models_dir = os.path.join(self.models_dir, "final")

        # Load preprocessing pipeline
        pipeline_path = os.path.join(self.models_dir, "preprocessing_pipeline.pkl")
        if not os.path.exists(pipeline_path):
            raise FileNotFoundError(f"Missing preprocessing pipeline: {pipeline_path}")
        self.pipeline = joblib.load(pipeline_path)

        # Load final model metadata
        info_path = os.path.join(self.models_dir, "final_model_info.pkl")
        if not os.path.exists(info_path):
            raise FileNotFoundError(f"Missing model metadata: {info_path}")
        self.final_model_info = joblib.load(info_path)

        # Load each final model
        self.models = {}
        for target, info in self.final_model_info.items():
            model_file = info["model_file"]
            model_path = os.path.join(self.final_models_dir, model_file)
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Missing model file for {target}: {model_path}")
            self.models[target] = joblib.load(model_path)

        # Feature order expected by preprocessing pipeline
        self.expected_features = list(self.pipeline.feature_names_in_)

    def validate_input(self, data: pd.DataFrame) -> None:
        """
        Verify that all 28 required raw feature columns are present in the input.

        Parameters
        ----------
        data : pd.DataFrame
            DataFrame containing raw patient features.
        """
        missing = [col for col in RAW_FEATURE_COLUMNS if col not in data.columns]
        if missing:
            raise ValueError(
                f"Input data is missing {len(missing)} required features: {missing}"
            )

    def predict(
        self,
        data: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]],
        clip: bool = True
    ) -> Union[Dict[str, float], List[Dict[str, float]]]:
        """
        Predict health risk scores for one or more patients.

        Parameters
        ----------
        data : pd.DataFrame, dict, or list of dicts
            Raw health information for patient(s).
        clip : bool, default=True
            Whether to bound predicted scores between 0.0 and 100.0.

        Returns
        -------
        dict or list of dicts
            Predicted risk scores for each health condition.
        """
        is_single = isinstance(data, dict)

        if is_single:
            df = pd.DataFrame([data])
        elif isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, pd.DataFrame):
            df = data.copy()
        else:
            raise TypeError(
                f"Expected dict, list of dicts, or pd.DataFrame, got {type(data).__name__}"
            )

        # 1. Validate raw inputs
        self.validate_input(df)

        # 2. Apply feature engineering
        engineered_df = create_engineered_features(df)

        # 3. Align columns to match pipeline input order
        aligned_df = engineered_df[self.expected_features].copy()

        # 4. Transform via saved pipeline
        processed_features = self.pipeline.transform(aligned_df)

        # 5. Generate predictions across all 5 models (caching multi-output predictions)
        cached_preds = {}
        predictions_by_target = {}

        for target in TARGET_COLUMNS:
            info = self.final_model_info[target]
            model_name = info["model_name"]
            model = self.models[target]
            target_idx = info["target_index"]

            if model_name not in cached_preds:
                cached_preds[model_name] = model.predict(processed_features)

            preds = cached_preds[model_name]
            scores = preds[:, target_idx] if preds.ndim == 2 else preds

            if clip:
                scores = np.clip(scores, 0.0, 100.0)

            predictions_by_target[target] = np.round(scores, 2)

        # 6. Format return structure
        results = []
        n_samples = len(df)
        for i in range(n_samples):
            patient_result = {
                target: float(predictions_by_target[target][i])
                for target in TARGET_COLUMNS
            }
            results.append(patient_result)

        return results[0] if is_single else results


# Cached singleton instance for quick module-level inference
_DEFAULT_PREDICTOR: Optional[HealthRiskPredictor] = None


def predict_health_risks(
    data: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]],
    models_dir: Optional[str] = None,
    clip: bool = True
) -> Union[Dict[str, float], List[Dict[str, float]]]:
    """
    Convenience function to predict health risk scores.

    Parameters
    ----------
    data : dict, list of dicts, or pd.DataFrame
        Raw health metrics for patient(s).
    models_dir : str, optional
        Path to models directory.
    clip : bool, default=True
        Whether to constrain predicted scores to [0, 100].

    Returns
    -------
    dict or list of dicts
        Predicted risk scores.
    """
    global _DEFAULT_PREDICTOR
    if _DEFAULT_PREDICTOR is None or models_dir is not None:
        _DEFAULT_PREDICTOR = HealthRiskPredictor(models_dir=models_dir)

    return _DEFAULT_PREDICTOR.predict(data, clip=clip)
