"""
Personalized Health Recommendation System - Machine Learning Source Package.
"""

from .feature_engineering import (
    RAW_FEATURE_COLUMNS,
    ENGINEERED_FEATURE_COLUMNS,
    ALL_FEATURE_COLUMNS,
    create_engineered_features,
    classify_bmi
)

from .prediction import (
    TARGET_COLUMNS,
    TARGET_LABELS,
    HealthRiskPredictor,
    predict_health_risks
)

from .recommendations import generate_recommendations

__all__ = [
    "RAW_FEATURE_COLUMNS",
    "ENGINEERED_FEATURE_COLUMNS",
    "ALL_FEATURE_COLUMNS",
    "TARGET_COLUMNS",
    "TARGET_LABELS",
    "create_engineered_features",
    "classify_bmi",
    "HealthRiskPredictor",
    "predict_health_risks",
    "generate_recommendations"
]
