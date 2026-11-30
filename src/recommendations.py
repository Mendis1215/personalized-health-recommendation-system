"""
Personalized Clinical and Lifestyle Recommendation Engine.

This module analyzes predicted risk scores, risk levels, and specific patient biomarkers
to generate actionable, evidence-based recommendations categorized across:
  1. Dietary Interventions
  2. Physical Activity & Fitness
  3. Lifestyle, Sleep & Habit Modifications
  4. Clinical Monitoring & Medical Follow-up
"""

from typing import Dict, List, Any


def generate_recommendations(
    predictions: Dict[str, Dict[str, Any]],
    patient_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Generate comprehensive, personalized recommendations based on predicted risks
    and individual patient biomarkers.

    Parameters
    ----------
    predictions : dict
        Output from format_risk_scores(), containing keys like 'diabetes_risk_score'
        with 'score', 'level', and 'name'.
    patient_data : dict
        Raw patient biomarkers and demographics (28 features).

    Returns
    -------
    dict
        Structured recommendations with overall summary, priority alerts, and condition-specific advisories.
    """
    diet_recs: List[Dict[str, str]] = []
    exercise_recs: List[Dict[str, str]] = []
    lifestyle_recs: List[Dict[str, str]] = []
    medical_recs: List[Dict[str, str]] = []
    priority_alerts: List[Dict[str, str]] = []

    # Extract risk levels
    diab_level = predictions.get("diabetes_risk_score", {}).get("level", "Low")
    diab_score = predictions.get("diabetes_risk_score", {}).get("score", 0.0)

    hyp_level = predictions.get("hypertension_risk_score", {}).get("level", "Low")
    hyp_score = predictions.get("hypertension_risk_score", {}).get("score", 0.0)

    heart_level = predictions.get("heart_disease_risk_score", {}).get("level", "Low")
    heart_score = predictions.get("heart_disease_risk_score", {}).get("score", 0.0)

    obesity_level = predictions.get("obesity_risk_score", {}).get("level", "Low")
    obesity_score = predictions.get("obesity_risk_score", {}).get("score", 0.0)

    chol_level = predictions.get("cholesterol_risk_score", {}).get("level", "Low")
    chol_score = predictions.get("cholesterol_risk_score", {}).get("score", 0.0)

    # Patient biomarkers
    bmi = patient_data.get("bmi", 22.0)
    systolic = patient_data.get("systolic_bp", 120.0)
    diastolic = patient_data.get("diastolic_bp", 80.0)
    glucose_fasting = patient_data.get("glucose_fasting", 90.0)
    hba1c = patient_data.get("hba1c", 5.2)
    chol_total = patient_data.get("cholesterol_total", 180.0)
    smoking = patient_data.get("smoking_status", "Never")
    activity_mins = patient_data.get("physical_activity_minutes_per_week", 150)
    sleep_hrs = patient_data.get("sleep_hours_per_day", 7.0)
    alcohol_units = patient_data.get("alcohol_consumption_per_week", 0)

    # -------------------------------------------------------------
    # 1. PRIORITY ALERTS (Immediate Attention Items)
    # -------------------------------------------------------------
    if systolic >= 140 or diastolic >= 90 or hyp_level == "High":
        priority_alerts.append({
            "title": "Hypertension Warning",
            "message": f"Blood pressure ({systolic:.0f}/{diastolic:.0f} mmHg) or predicted hypertension risk ({hyp_score}%) is elevated. Schedule a clinical cardiovascular check.",
            "severity": "high"
        })

    if glucose_fasting >= 126 or hba1c >= 6.5 or diab_level == "High":
        priority_alerts.append({
            "title": "Glycemic Control Alert",
            "message": f"Fasting glucose ({glucose_fasting} mg/dL) or HbA1c ({hba1c}%) suggests pre-diabetes or diabetes risk ({diab_score}%). Seek an endocrinologist evaluation.",
            "severity": "high"
        })

    if heart_level == "High":
        priority_alerts.append({
            "title": "Cardiovascular Risk Elevated",
            "message": f"Estimated Heart Disease risk is {heart_score}%. Comprehensive lipid assessment and ECG screening are advised.",
            "severity": "high"
        })

    if smoking == "Current":
        priority_alerts.append({
            "title": "Smoking Risk Multiplier",
            "message": "Current tobacco use exponentially amplifies cardiovascular, stroke, and arterial disease susceptibility.",
            "severity": "medium"
        })

    # -------------------------------------------------------------
    # 2. DIETARY RECOMMENDATIONS
    # -------------------------------------------------------------
    if diab_level in ["Moderate", "High"] or glucose_fasting > 100:
        diet_recs.append({
            "title": "Low Glycemic Index (GI) Nutrition",
            "detail": "Prioritize complex carbohydrates (steel-cut oats, quinoa, lentils) over refined grains and sugary beverages to maintain steady postprandial glucose levels."
        })
        diet_recs.append({
            "title": "Dietary Fiber Optimization",
            "detail": "Target at least 30-35g of daily soluble and insoluble dietary fiber from legumes, cruciferous vegetables, and chia seeds."
        })

    if hyp_level in ["Moderate", "High"] or systolic > 130:
        diet_recs.append({
            "title": "DASH Nutritional Framework",
            "detail": "Adopt the Dietary Approaches to Stop Hypertension (DASH) protocol: increase potassium-rich foods (spinach, bananas, avocados) and strictly restrict dietary sodium to < 2,000 mg/day."
        })

    if chol_level in ["Moderate", "High"] or chol_total > 200:
        diet_recs.append({
            "title": "Lipid-Lowering Healthy Fats",
            "detail": "Replace saturated and trans fats with monounsaturated and polyunsaturated fats (extra virgin olive oil, walnuts, wild salmon rich in Omega-3 fatty acids)."
        })

    if obesity_level in ["Moderate", "High"] or bmi >= 25.0:
        diet_recs.append({
            "title": "Caloric Density & Portion Control",
            "detail": "Maintain a sustainable caloric deficit of 300-500 kcal/day with structured meal timing and hydration (aim for 2.5L water daily)."
        })

    if not diet_recs:
        diet_recs.append({
            "title": "Balanced Mediterranean Maintenance",
            "detail": "Continue your well-balanced dietary routine emphasizing fresh produce, lean proteins, whole grains, and antioxidant-rich berries."
        })

    # -------------------------------------------------------------
    # 3. PHYSICAL ACTIVITY RECOMMENDATIONS
    # -------------------------------------------------------------
    if activity_mins < 150:
        exercise_recs.append({
            "title": "Aerobic Activity Ramp-Up",
            "detail": f"Current activity ({activity_mins} min/week) is below the WHO recommended baseline. Gradually increase to 150-300 minutes of moderate-intensity aerobic exercise (e.g., brisk walking, cycling, swimming)."
        })
    else:
        exercise_recs.append({
            "title": "Sustain Aerobic Conditioning",
            "detail": f"Great job exceeding the baseline with {activity_mins} min/week! Maintain consistency across 4-5 sessions per week."
        })

    if obesity_level in ["Moderate", "High"] or diab_level in ["Moderate", "High"]:
        exercise_recs.append({
            "title": "Progressive Resistance Training",
            "detail": "Perform resistance or strength training 2-3 times per week. Muscle tissue acts as a major glucose sink, significantly improving insulin sensitivity and resting metabolic rate."
        })

    if hyp_level in ["Moderate", "High"]:
        exercise_recs.append({
            "title": "Zone-2 Cardio for Vascular Elasticity",
            "detail": "Incorporate 30 minutes of low-to-moderate continuous Zone-2 cardio 3 times weekly to promote arterial compliance and reduce vascular peripheral resistance."
        })

    # -------------------------------------------------------------
    # 4. LIFESTYLE, SLEEP & HABITS
    # -------------------------------------------------------------
    if sleep_hrs < 7.0:
        lifestyle_recs.append({
            "title": "Sleep Hygiene & Recovery",
            "detail": f"Sleep duration ({sleep_hrs} hours) is below recommended restorative thresholds. Aim for 7-8 hours per night; sleep deprivation triggers cortisol spikes and elevates blood pressure."
        })

    if smoking == "Current":
        lifestyle_recs.append({
            "title": "Smoking Cessation Program",
            "detail": "Consult your primary physician regarding nicotine replacement therapy (NRT) or behavioral cessation support. Cardiovascular risk drops significantly within 12 months of cessation."
        })
    elif smoking == "Former":
        lifestyle_recs.append({
            "title": "Maintain Smoke-Free Status",
            "detail": "Continue avoiding second-hand smoke exposure and maintain clean respiratory habits."
        })

    if alcohol_units > 7:
        lifestyle_recs.append({
            "title": "Moderate Alcohol Intake",
            "detail": f"Current consumption ({alcohol_units} drinks/week) should be moderated to reduce hepatic strain and triglyceride accumulation."
        })

    if patient_data.get("screen_time_hours_per_day", 0) > 6:
        lifestyle_recs.append({
            "title": "Sedentary Screen-Break Protocol",
            "detail": "Implement the 50/10 rule: for every 50 minutes of seated screen time, engage in 10 minutes of standing or light mobility."
        })

    if not lifestyle_recs:
        lifestyle_recs.append({
            "title": "Stress & Circadian Rhythm Alignment",
            "detail": "Maintain regular wake/sleep schedules and integrate daily mindfulness, deep breathing, or light outdoor walking."
        })

    # -------------------------------------------------------------
    # 5. CLINICAL MONITORING & FOLLOW-UP
    # -------------------------------------------------------------
    if any(lvl == "High" for lvl in [diab_level, hyp_level, heart_level, obesity_level, chol_level]):
        medical_recs.append({
            "title": "Comprehensive Physician Consultation",
            "detail": "One or more risk indicators are categorized as High. Schedule a clinical consultation with your primary care provider for diagnostic confirmation."
        })
    else:
        medical_recs.append({
            "title": "Annual Preventive Wellness Exam",
            "detail": "Continue routine annual wellness checkups including standard blood chemistry and vitals monitoring."
        })

    if diab_level in ["Moderate", "High"]:
        medical_recs.append({
            "title": "Fasting Blood Glucose & HbA1c Testing",
            "detail": "Schedule an HbA1c test every 3 to 6 months to evaluate 90-day glycemic trends."
        })

    if chol_level in ["Moderate", "High"] or heart_level in ["Moderate", "High"]:
        medical_recs.append({
            "title": "Complete Fasting Lipid Panel",
            "detail": "Retest Total Cholesterol, LDL-C, HDL-C, and Triglycerides to determine whether pharmacological or targeted lifestyle lipid management is needed."
        })

    if hyp_level in ["Moderate", "High"]:
        medical_recs.append({
            "title": "Home Blood Pressure Log",
            "detail": "Maintain a calibrated morning and evening blood pressure log for 14 consecutive days to share with your physician."
        })

    # Overall health score index (0-100, where higher is healthier)
    avg_risk = sum([diab_score, hyp_score, heart_score, obesity_score, chol_score]) / 5.0
    wellness_score = round(max(0.0, min(100.0, 100.0 - avg_risk)), 1)

    if wellness_score >= 75.0:
        overall_status = "Optimal"
        status_color = "emerald"
    elif wellness_score >= 50.0:
        overall_status = "Moderate / Fair"
        status_color = "amber"
    else:
        overall_status = "High Clinical Alert"
        status_color = "rose"

    return {
        "wellness_score": wellness_score,
        "overall_status": overall_status,
        "status_color": status_color,
        "priority_alerts": priority_alerts,
        "diet": diet_recs,
        "exercise": exercise_recs,
        "lifestyle": lifestyle_recs,
        "medical": medical_recs
    }
