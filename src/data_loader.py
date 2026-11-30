"""
Data Loading Module for Personalized Health Recommendation System.
"""

from typing import Optional
import os
import pandas as pd


def get_project_root() -> str:
    """Return the absolute path to the project root directory."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_raw_data(filepath: Optional[str] = None) -> pd.DataFrame:
    """Load the raw health dataset."""
    if filepath is None:
        filepath = os.path.join(get_project_root(), "data", "raw", "health_risk_dataset.csv")
    return pd.read_csv(filepath)


def load_cleaned_data(filepath: Optional[str] = None) -> pd.DataFrame:
    """Load the cleaned interim dataset."""
    if filepath is None:
        filepath = os.path.join(get_project_root(), "data", "interim", "clean_health_data.csv")
    return pd.read_csv(filepath)


def load_processed_splits(data_dir: Optional[str] = None):
    """Load X_train, X_test, y_train, y_test."""
    if data_dir is None:
        data_dir = os.path.join(get_project_root(), "data", "processed")
    
    X_train = pd.read_csv(os.path.join(data_dir, "X_train.csv"))
    X_test = pd.read_csv(os.path.join(data_dir, "X_test.csv"))
    y_train = pd.read_csv(os.path.join(data_dir, "y_train.csv"))
    y_test = pd.read_csv(os.path.join(data_dir, "y_test.csv"))
    
    return X_train, X_test, y_train, y_test
