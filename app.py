"""
Flask Application for Personalized Health Recommendation System.
Provides Web Interface, Health Check, Real-time Risk Prediction API,
Gemini AI Clinical Advisory Engine, and MongoDB Assessment Persistence.
"""

import os
import sys
from typing import Dict, Any, Tuple, Optional
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

# Ensure root folder is accessible for module imports
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.prediction import HealthRiskPredictor
from src.feature_engineering import RAW_FEATURE_COLUMNS
from src.utils import format_risk_scores
from src.gemini_advisor import generate_gemini_recommendations
from src.database import db_instance

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)
app.config["JSON_SORT_KEYS"] = False
CORS(app)

# Initialize predictor singleton
try:
    predictor = HealthRiskPredictor()
    predictor_status = "ready"
    predictor_error = None
except Exception as e:
    predictor = None
    predictor_status = "error"
    predictor_error = str(e)


# Neutral defaults for optional UI-omitted socioeconomic fields so the ML pipeline stays unchanged
DEFAULT_OPTIONAL_FEATURES = {
    "education_level": "Graduate",
    "income_level": "Middle",
    "employment_status": "Employed"
}

ERROR_MESSAGES = {
    "en": {
        "missing_fields": "Missing {count} required field(s): {fields}",
        "bp_invalid": "Systolic Blood Pressure must be strictly greater than Diastolic Blood Pressure.",
        "age_range": "Age must be between 1 and 120.",
        "bmi_range": "BMI must be within plausible clinical range (5 - 80).",
        "invalid_format": "Invalid value format: {detail}",
        "empty_request": "Empty or invalid request. Please provide JSON or form data.",
        "prediction_failed": "Prediction failed: {detail}"
    },
    "si": {
        "missing_fields": "අත්‍යවශ්‍ය දත්ත {count}ක් අඩුය: {fields}",
        "bp_invalid": "ඉහළ රුධිර පීඩනය (Systolic) අනිවාර්යයෙන්ම පහළ රුධිර පීඩනයට (Diastolic) වඩා වැඩි විය යුතුය.",
        "age_range": "වයස අවුරුදු 1ත් 120ත් අතර විය යුතුය.",
        "bmi_range": "BMI අගය සායනිකව පිළිගත හැකි පරාසයේ (5 - 80) පැවතිය යුතුය.",
        "invalid_format": "වැරදි අගය ආකෘතියකි: {detail}",
        "empty_request": "හිස් හෝ වලංගු නොවන ඉල්ලීමකි. කරුණාකර වලංගු දත්ත ඇතුළත් කරන්න.",
        "prediction_failed": "පුරෝකථනය අසාර්ථක විය: {detail}"
    }
}


def _err_msg(key: str, lang: str = "en", **kwargs: Any) -> str:
    """Return a localized backend error message for English ('en') or Sinhala ('si')."""
    norm_lang = "si" if str(lang).lower().startswith("si") else "en"
    template = ERROR_MESSAGES[norm_lang][key]
    return template.format(**kwargs)


def _validate_payload(data: Dict[str, Any], lang: str = "en") -> Tuple[bool, Any]:
    """Validate and cast 28 input fields from incoming JSON or Form."""
    normalized_data = dict(data)
    for col, default_val in DEFAULT_OPTIONAL_FEATURES.items():
        if not normalized_data.get(col):
            normalized_data[col] = default_val

    missing = [col for col in RAW_FEATURE_COLUMNS if col not in normalized_data]
    if missing:
        return False, _err_msg("missing_fields", lang, count=len(missing), fields=missing)

    cleaned: Dict[str, Any] = {}
    
    # Categorical fields
    str_fields = [
        "gender", "ethnicity", "education_level", "income_level",
        "employment_status", "smoking_status"
    ]
    # Binary int fields
    binary_fields = [
        "family_history_diabetes", "hypertension_history", "cardiovascular_history"
    ]

    try:
        for k, v in normalized_data.items():
            if k not in RAW_FEATURE_COLUMNS:
                continue
            if k in str_fields:
                cleaned[k] = str(v).strip()
            elif k in binary_fields:
                cleaned[k] = int(float(v))
            else:
                cleaned[k] = float(v)

        # Basic clinical validity checks
        if cleaned.get("systolic_bp", 0) <= cleaned.get("diastolic_bp", 0):
            return False, _err_msg("bp_invalid", lang)
        if cleaned.get("Age", 0) <= 0 or cleaned.get("Age", 0) > 120:
            return False, _err_msg("age_range", lang)
        if cleaned.get("bmi", 0) <= 5 or cleaned.get("bmi", 0) > 80:
            return False, _err_msg("bmi_range", lang)

        return True, cleaned

    except (ValueError, TypeError) as err:
        return False, _err_msg("invalid_format", lang, detail=str(err))


@app.route("/")
def index():
    """Render landing page and health risk assessment form."""
    return render_template(
        "index.html",
        raw_features=RAW_FEATURE_COLUMNS,
        status=predictor_status
    )


@app.route("/health", methods=["GET"])
def health():
    """System health, ML model status, and MongoDB/Gemini readiness endpoint."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_configured = bool(gemini_key and gemini_key != "your_gemini_api_key_here")

    db_status = db_instance.get_status()

    return jsonify({
        "status": predictor_status,
        "models_loaded": predictor is not None,
        "required_raw_features": len(RAW_FEATURE_COLUMNS),
        "expected_pipeline_features": len(predictor.expected_features) if predictor else 0,
        "database": db_status,
        "gemini_ai": {
            "configured": gemini_configured,
            "model": os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")
        },
        "error": predictor_error
    })


@app.route("/api/predict", methods=["POST"])
def predict():
    """
    Accept patient health features, predict 5 risk scores, generate Gemini recommendations,
    and persist the clinical record to MongoDB.
    """
    if predictor is None:
        return jsonify({
            "success": False,
            "error": f"ML Predictor is not ready: {predictor_error}"
        }), 503

    payload = request.get_json(silent=True)
    if not payload and request.form:
        payload = request.form.to_dict()

    if not payload:
        return jsonify({
            "success": False,
            "error": _err_msg("empty_request", "en")
        }), 400

    lang = payload.get("lang", "en")
    is_valid, result_or_err = _validate_payload(payload, lang=lang)
    if not is_valid:
        return jsonify({
            "success": False,
            "error": result_or_err
        }), 422

    try:
        raw_input = result_or_err
        patient_name = payload.get("patient_name") or payload.get("name")
        patient_id = payload.get("patient_id")
        patient_email = payload.get("patient_email") or payload.get("email")

        # 1. Run Machine Learning Prediction
        raw_predictions = predictor.predict(raw_input, clip=True)
        formatted_risks = format_risk_scores(raw_predictions)

        # 2. Generate Recommendations (Gemini AI with automatic fallback, in user's selected language)
        recommendations = generate_gemini_recommendations(formatted_risks, raw_input, lang=lang)

        # 3. Persist to MongoDB
        db_res = db_instance.save_assessment(
            patient_data=raw_input,
            predictions=formatted_risks,
            recommendations=recommendations,
            patient_id=patient_id,
            patient_name=patient_name,
            patient_email=patient_email
        )

        return jsonify({
            "success": True,
            "patient_data": raw_input,
            "predictions": formatted_risks,
            "recommendations": recommendations,
            "database_record": db_res
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": _err_msg("prediction_failed", lang, detail=str(e))
        }), 500


@app.route("/api/history/<patient_id>", methods=["GET"])
def get_history(patient_id: str):
    """Retrieve historical assessment records for a patient from MongoDB."""
    limit = request.args.get("limit", default=20, type=int)
    history = db_instance.get_patient_history(patient_id, limit=limit)
    return jsonify({
        "success": True,
        "patient_id": patient_id,
        "count": len(history),
        "history": history
    })


@app.route("/api/recent-assessments", methods=["GET"])
def get_recent():
    """Retrieve recent assessments saved in MongoDB."""
    limit = request.args.get("limit", default=10, type=int)
    recent = db_instance.get_recent_assessments(limit=limit)
    return jsonify({
        "success": True,
        "count": len(recent),
        "assessments": recent
    })


@app.route("/api/assessment/<assessment_id>", methods=["GET"])
def get_assessment(assessment_id: str):
    """Retrieve a single saved assessment record by assessment_id."""
    doc = db_instance.get_assessment_by_id(assessment_id)
    if not doc:
        return jsonify({
            "success": False,
            "error": f"Assessment '{assessment_id}' not found."
        }), 404

    return jsonify({
        "success": True,
        "assessment": doc
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Health Recommendation System on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
