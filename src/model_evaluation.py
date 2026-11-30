"""
Model Evaluation and Training Helper Utilities.
"""

from typing import Dict, List, Any
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray, target_columns: List[str], model_name: str = "Model") -> pd.DataFrame:
    """Calculate MAE, RMSE, and R2 for multi-target predictions."""
    records = []
    for i, target in enumerate(target_columns):
        yt = y_true[:, i]
        yp = y_pred[:, i]
        mae = mean_absolute_error(yt, yp)
        rmse = np.sqrt(mean_squared_error(yt, yp))
        r2 = r2_score(yt, yp)
        records.append({
            "Model": model_name,
            "Target": target,
            "MAE": round(mae, 4),
            "RMSE": round(rmse, 4),
            "R2": round(r2, 4)
        })
    return pd.DataFrame(records)
