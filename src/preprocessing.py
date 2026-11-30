"""
Preprocessing Module for Personalized Health Recommendation System.
"""

from typing import Optional, List
import os
import joblib
import pandas as pd
import numpy as np


def load_preprocessing_pipeline(pipeline_path: Optional[str] = None):
    """Load the saved scikit-learn ColumnTransformer / Pipeline."""
    if pipeline_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pipeline_path = os.path.join(base_dir, "models", "preprocessing_pipeline.pkl")
    
    if not os.path.exists(pipeline_path):
        raise FileNotFoundError(f"Pipeline not found at: {pipeline_path}")
    
    return joblib.load(pipeline_path)


def transform_features(data: pd.DataFrame, pipeline=None) -> np.ndarray:
    """Transform an engineered feature DataFrame using the pipeline."""
    if pipeline is None:
        pipeline = load_preprocessing_pipeline()
    return pipeline.transform(data)
