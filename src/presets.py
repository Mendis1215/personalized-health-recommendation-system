"""
Preset patient profiles for quick form population, testing, and demonstration.
All 28 raw features match the exact requirements of the ML pipeline.
"""

from typing import Dict, Any

PRESET_PROFILES: Dict[str, Dict[str, Any]] = {
    "healthy": {
        "label": "Low Risk / Healthy Individual",
        "description": "Young adult with balanced diet, active lifestyle, normal biomarkers, and no chronic condition history.",
        "data": {
            "Age": 28,
            "gender": "Female",
            "ethnicity": "Asian",
            "education_level": "Bachelor",
            "income_level": "Middle",
            "employment_status": "Employed",
            "smoking_status": "Never",
            "alcohol_consumption_per_week": 1,
            "physical_activity_minutes_per_week": 240,
            "diet_score": 8.5,
            "sleep_hours_per_day": 7.5,
            "screen_time_hours_per_day": 4.0,
            "family_history_diabetes": 0,
            "hypertension_history": 0,
            "cardiovascular_history": 0,
            "bmi": 21.5,
            "waist_to_hip_ratio": 0.75,
            "systolic_bp": 115.0,
            "diastolic_bp": 74.0,
            "heart_rate": 66.0,
            "cholesterol_total": 165.0,
            "hdl_cholesterol": 60.0,
            "ldl_cholesterol": 90.0,
            "triglycerides": 105.0,
            "glucose_fasting": 84.0,
            "glucose_postprandial": 110.0,
            "insulin_level": 7.0,
            "hba1c": 5.1
        }
    },
    "moderate": {
        "label": "Moderate / Borderline Risk Individual",
        "description": "Middle-aged adult with sedentary habits, elevated BP, borderline fasting glucose, and family history.",
        "data": {
            "Age": 46,
            "gender": "Male",
            "ethnicity": "Caucasian",
            "education_level": "Bachelor",
            "income_level": "Middle",
            "employment_status": "Employed",
            "smoking_status": "Former",
            "alcohol_consumption_per_week": 4,
            "physical_activity_minutes_per_week": 90,
            "diet_score": 5.5,
            "sleep_hours_per_day": 6.0,
            "screen_time_hours_per_day": 7.0,
            "family_history_diabetes": 1,
            "hypertension_history": 1,
            "cardiovascular_history": 0,
            "bmi": 27.2,
            "waist_to_hip_ratio": 0.89,
            "systolic_bp": 134.0,
            "diastolic_bp": 86.0,
            "heart_rate": 75.0,
            "cholesterol_total": 215.0,
            "hdl_cholesterol": 44.0,
            "ldl_cholesterol": 135.0,
            "triglycerides": 180.0,
            "glucose_fasting": 108.0,
            "glucose_postprandial": 145.0,
            "insulin_level": 14.0,
            "hba1c": 5.8
        }
    },
    "high": {
        "label": "High Risk / Chronic Warning Individual",
        "description": "Older adult with hypertension, smoking history, dyslipidemia, pre-diabetic glucose levels, and high BMI.",
        "data": {
            "Age": 58,
            "gender": "Male",
            "ethnicity": "Other",
            "education_level": "High School",
            "income_level": "Low",
            "employment_status": "Employed",
            "smoking_status": "Current",
            "alcohol_consumption_per_week": 8,
            "physical_activity_minutes_per_week": 30,
            "diet_score": 3.0,
            "sleep_hours_per_day": 5.0,
            "screen_time_hours_per_day": 8.5,
            "family_history_diabetes": 1,
            "hypertension_history": 1,
            "cardiovascular_history": 1,
            "bmi": 32.8,
            "waist_to_hip_ratio": 0.98,
            "systolic_bp": 155.0,
            "diastolic_bp": 98.0,
            "heart_rate": 84.0,
            "cholesterol_total": 265.0,
            "hdl_cholesterol": 34.0,
            "ldl_cholesterol": 178.0,
            "triglycerides": 255.0,
            "glucose_fasting": 136.0,
            "glucose_postprandial": 195.0,
            "insulin_level": 24.0,
            "hba1c": 6.8
        }
    }
}
