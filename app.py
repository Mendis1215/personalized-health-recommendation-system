"""
Flask Application for Personalized Health Recommendation System.
Provides Web Interface, Health Check, Preset Demographics, and Real-time Risk Prediction API.
"""

import os
import sys
from typing import Dict, Any, Tuple
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Ensure root folder is accessible for module imports
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.prediction import HealthRiskPredictor, predict_health_risks
from src.feature_engineering import RAW_FEATURE_COLUMNS
from src.utils import format_risk_scores
from src.presets import PRESET_PROFILES
from src.recommendations import generate_recommendations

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


def _validate_payload(data: Dict[str, Any]) -> Tuple[bool, Any]:
    """Validate and cast 28 input fields from incoming JSON or Form."""
    missing = [col for col in RAW_FEATURE_COLUMNS if col not in data]
    if missing:
        return False, f"Missing {len(missing)} required field(s): {missing}"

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
        for k, v in data.items():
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
            return False, "Systolic Blood Pressure must be strictly greater than Diastolic Blood Pressure."
        if cleaned.get("Age", 0) <= 0 or cleaned.get("Age", 0) > 120:
            return False, "Age must be between 1 and 120."
        if cleaned.get("bmi", 0) <= 5 or cleaned.get("bmi", 0) > 80:
            return False, "BMI must be within plausible clinical range (5 - 80)."

        return True, cleaned

    except (ValueError, TypeError) as err:
        return False, f"Invalid value format: {str(err)}"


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
    """System health and ML model status endpoint."""
    return jsonify({
        "status": predictor_status,
        "models_loaded": predictor is not None,
        "required_raw_features": len(RAW_FEATURE_COLUMNS),
        "expected_pipeline_features": len(predictor.expected_features) if predictor else 0,
        "error": predictor_error
    })


@app.route("/api/presets", methods=["GET"])
def get_presets():
    """Return preset patient profiles for quick demo and testing."""
    return jsonify({
        "success": True,
        "presets": PRESET_PROFILES
    })


@app.route("/api/predict", methods=["POST"])
def predict():
    """
    Accept 28 patient health features and output 5 health risk scores and clinical levels.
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
            "error": "Empty or invalid request. Please provide JSON or form data."
        }), 400

    is_valid, result_or_err = _validate_payload(payload)
    if not is_valid:
        return jsonify({
            "success": False,
            "error": result_or_err
        }), 422

    try:
        raw_input = result_or_err
        # Run prediction
        raw_predictions = predictor.predict(raw_input, clip=True)
        # Format with labels and risk categories (Low / Moderate / High)
        formatted_risks = format_risk_scores(raw_predictions)
        # Generate personalized recommendations
        recommendations = generate_recommendations(formatted_risks, raw_input)

        return jsonify({
            "success": True,
            "patient_data": raw_input,
            "predictions": formatted_risks,
            "recommendations": recommendations
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Prediction failed: {str(e)}"
        }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Health Recommendation System on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
