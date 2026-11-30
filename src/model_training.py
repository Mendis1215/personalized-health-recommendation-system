"""
Model Training Utility Module.
"""

from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor


def get_candidate_models():
    """Return dictionary of candidate regression models configured for the project."""
    return {
        "Linear Regression": LinearRegression(),
        "Ridge Regression": Ridge(alpha=1.0),
        "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=4),
        "Gradient Boosting": MultiOutputRegressor(
            GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42)
        ),
        "Extra Trees": ExtraTreesRegressor(n_estimators=100, random_state=42, n_jobs=4)
    }
