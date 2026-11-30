"""
Utility Module for Personalized Health Recommendation System.
"""

from typing import Dict, Any


def format_risk_scores(scores: Dict[str, float]) -> Dict[str, Dict[str, Any]]:
    """
    Format predicted raw risk scores with labels and clinical risk bands.
    Bands:
      - Low: < 35.0
      - Moderate: 35.0 - 65.0
      - High: > 65.0
    """
    formatted = {}
    label_map = {
        "diabetes_risk_score": "Diabetes",
        "hypertension_risk_score": "Hypertension",
        "heart_disease_risk_score": "Heart Disease",
        "obesity_risk_score": "Obesity",
        "cholesterol_risk_score": "Cholesterol"
    }
    
    for key, val in scores.items():
        name = label_map.get(key, key)
        if val < 35.0:
            level = "Low"
        elif val <= 65.0:
            level = "Moderate"
        else:
            level = "High"
            
        formatted[key] = {
            "name": name,
            "score": round(val, 2),
            "level": level
        }
        
    return formatted
