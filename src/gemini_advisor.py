"""
Gemini AI Clinical & Lifestyle Recommendation Engine.

Connects to Google's Gemini API to generate personalized, empathetic,
and evidence-based health recommendations matching the 4 key clinical pillars:
  1. Dietary Guidelines
  2. Physical Activity & Fitness
  3. Lifestyle, Sleep & Habits
  4. Clinical Monitoring & Follow-up

Includes an automatic failover to the local rule-based clinical engine (src/recommendations.py)
if the Gemini API key is unset, unreachable, or rate-limited.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
import requests
from dotenv import load_dotenv

# Load local environment configuration
load_dotenv()

from .recommendations import generate_recommendations as generate_rule_based_recommendations

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest").strip()

# Fallback Gemini models in case primary model is unavailable or overloaded
FALLBACK_GEMINI_MODELS = [
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-flash-latest",
]


def build_clinical_prompt(
    predictions: Dict[str, Dict[str, Any]],
    patient_data: Dict[str, Any],
    lang: str = "en"
) -> str:
    """
    Construct an objective, context-rich medical prompt for the Gemini LLM.
    Supports English ('en') and Sinhala ('si') recommendation output.
    """
    lang = "si" if str(lang).lower().startswith("si") else "en"
    lang_instruction = (
        "\n[LANGUAGE REQUIREMENT]\n"
        "Write ALL human-readable text fields ('title', 'message', and 'detail' inside priority_alerts, diet, exercise, lifestyle, and medical) in natural, clear, polite SINHALA (සිංහල Unicode script) suitable for a Sri Lankan patient.\n"
        "Keep ALL JSON keys in English, keep 'overall_status' strictly one of ('Optimal', 'Moderate / Fair', 'High Clinical Alert'), and keep 'severity' strictly ('high' or 'medium')."
        if lang == "si"
        else "\n[LANGUAGE REQUIREMENT]\nWrite all text fields in clear, professional English."
    )

    prompt = f"""You are an advanced Clinical Decision Support AI assisting a preventive healthcare clinic.
A patient has completed a multi-marker health evaluation. Our supervised machine learning models predict the following 5 chronic disease risk scores:

[PREDICTED RISK PROFILE]
- Diabetes Risk: {predictions.get('diabetes_risk_score', {}).get('score', 0)}% ({predictions.get('diabetes_risk_score', {}).get('level', 'Low')})
- Hypertension Risk: {predictions.get('hypertension_risk_score', {}).get('score', 0)}% ({predictions.get('hypertension_risk_score', {}).get('level', 'Low')})
- Heart Disease Risk: {predictions.get('heart_disease_risk_score', {}).get('score', 0)}% ({predictions.get('heart_disease_risk_score', {}).get('level', 'Low')})
- Obesity Risk: {predictions.get('obesity_risk_score', {}).get('score', 0)}% ({predictions.get('obesity_risk_score', {}).get('level', 'Low')})
- Cholesterol Risk: {predictions.get('cholesterol_risk_score', {}).get('score', 0)}% ({predictions.get('cholesterol_risk_score', {}).get('level', 'Low')})

[KEY PATIENT BIOMARKERS & DEMOGRAPHICS]
- Age: {patient_data.get('Age')} | Gender: {patient_data.get('gender')} | BMI: {patient_data.get('bmi')}
- Blood Pressure: {patient_data.get('systolic_bp')}/{patient_data.get('diastolic_bp')} mmHg | Resting Heart Rate: {patient_data.get('heart_rate')} bpm
- Fasting Glucose: {patient_data.get('glucose_fasting')} mg/dL | Postprandial: {patient_data.get('glucose_postprandial')} mg/dL | HbA1c: {patient_data.get('hba1c')}%
- Lipid Panel: Total Chol: {patient_data.get('cholesterol_total')} mg/dL | LDL: {patient_data.get('ldl_cholesterol')} | HDL: {patient_data.get('hdl_cholesterol')} | Triglycerides: {patient_data.get('triglycerides')}
- Lifestyle: Smoking: {patient_data.get('smoking_status')} | Alcohol: {patient_data.get('alcohol_consumption_per_week')} drinks/week | Activity: {patient_data.get('physical_activity_minutes_per_week')} mins/week
- Sleep: {patient_data.get('sleep_hours_per_day')} hrs/day | Screen Time: {patient_data.get('screen_time_hours_per_day')} hrs/day
{lang_instruction}

[INSTRUCTIONS]
Generate an evidence-based clinical and lifestyle recommendation in STRICT JSON format with NO markdown code-block ticks (no ```json or ```).
The JSON MUST follow this exact schema:
{{
  "wellness_score": <number between 0 and 100 representing overall health composite>,
  "overall_status": "<Optimal | Moderate / Fair | High Clinical Alert>",
  "priority_alerts": [
    {{
      "title": "<Short Warning Title>",
      "message": "<Detailed clinical explanation>",
      "severity": "<high | medium>"
    }}
  ],
  "diet": [
    {{
      "title": "<Guideline Title (e.g. DASH Protocol, Low Glycemic Index)>",
      "detail": "<Specific nutritional action item based on their biomarkers>"
    }}
  ],
  "exercise": [
    {{
      "title": "<Fitness Category Title (e.g. Sustained Aerobic Conditioning, Zone-2 Cardio)>",
      "detail": "<Actionable target exercise minutes, intensity, or resistance routine>"
    }}
  ],
  "lifestyle": [
    {{
      "title": "<Lifestyle Title (e.g. Circadian Sleep Hygiene, Smoking Cessation)>",
      "detail": "<Targeted behavioral modification advice>"
    }}
  ],
  "medical": [
    {{
      "title": "<Medical Action Title (e.g. Home Blood Pressure Log, Fasting Lipid Retest)>",
      "detail": "<Specific physician consult guidelines and diagnostic laboratory tests>"
    }}
  ]
}}

Provide 2 to 4 high-value, individualized recommendations under each category. Ground your advice in clinical evidence (AHA, ADA, WHO guidelines)."""
    return prompt


def generate_gemini_recommendations(
    predictions: Dict[str, Dict[str, Any]],
    patient_data: Dict[str, Any],
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    lang: str = "en"
) -> Dict[str, Any]:
    """
    Call Gemini API to generate tailored clinical advice.
    Falls back cleanly to the rule-based clinical engine if unavailable.
    """
    lang = "si" if str(lang).lower().startswith("si") else "en"
    key = (api_key or os.getenv("GEMINI_API_KEY", "") or GEMINI_API_KEY).strip()
    primary_mod = (model or os.getenv("GEMINI_MODEL", "") or GEMINI_MODEL).strip()

    # If key is absent, use rule-based engine directly
    if not key or key == "your_gemini_api_key_here":
        fallback_res = generate_rule_based_recommendations(predictions, patient_data, lang=lang)
        fallback_res["source"] = "rule-based (Gemini API key not configured)"
        return fallback_res

    prompt = build_clinical_prompt(predictions, patient_data, lang=lang)
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json"
        }
    }

    # Build ordered unique candidate model list starting with primary_mod
    models_to_try = [primary_mod] + [m for m in FALLBACK_GEMINI_MODELS if m != primary_mod]

    for mod in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{mod}:generateContent?key={key}"
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=25)

            if response.status_code == 200:
                data = response.json()
                raw_text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                )
                clean_text = raw_text.strip()
                if clean_text.startswith("```"):
                    clean_text = clean_text.strip("`")
                    if clean_text.startswith("json"):
                        clean_text = clean_text[4:].strip()

                parsed = json.loads(clean_text)

                # Ensure required keys exist using rule-based defaults if omitted
                defaults = generate_rule_based_recommendations(predictions, patient_data, lang=lang)
                for req_key in ["wellness_score", "overall_status", "priority_alerts", "diet", "exercise", "lifestyle", "medical"]:
                    if req_key not in parsed or parsed[req_key] is None:
                        parsed[req_key] = defaults[req_key]

                parsed["lang"] = lang
                parsed["source"] = f"Gemini AI ({mod})"
                return parsed
            else:
                logger.warning(f"Gemini API ({mod}) returned status {response.status_code}: {response.text[:200]}")
        except Exception as exc:
            logger.warning(f"Gemini API ({mod}) request failed ({str(exc)}); trying next model if available.")

    # Graceful fallback to established rule-based engine
    fallback = generate_rule_based_recommendations(predictions, patient_data, lang=lang)
    fallback["source"] = "rule-based fallback (Gemini unavailable)"
    return fallback
