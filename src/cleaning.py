"""
Data Cleaning Module for Personalized Health Recommendation System.
"""

import pandas as pd


def clean_health_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean raw health risk dataset:
    - Drops duplicates.
    - Removes invalid blood pressure records (systolic_bp <= diastolic_bp or <= 0).
    - Resets index.
    """
    cleaned = df.copy()
    cleaned = cleaned.drop_duplicates()
    
    # Blood pressure validation: systolic must be strictly greater than diastolic
    invalid_bp = cleaned[
        (cleaned["systolic_bp"] <= 0) |
        (cleaned["diastolic_bp"] <= 0) |
        (cleaned["systolic_bp"] <= cleaned["diastolic_bp"])
    ]
    
    if len(invalid_bp) > 0:
        cleaned = cleaned.drop(invalid_bp.index).reset_index(drop=True)
        
    return cleaned
