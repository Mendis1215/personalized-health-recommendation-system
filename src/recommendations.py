"""
Personalized Clinical and Lifestyle Recommendation Engine.

This module analyzes predicted risk scores, risk levels, and specific patient biomarkers
to generate actionable, evidence-based recommendations in English ('en') or Sinhala ('si')
categorized across:
  1. Dietary Interventions
  2. Physical Activity & Fitness
  3. Lifestyle, Sleep & Habit Modifications
  4. Clinical Monitoring & Medical Follow-up
"""

from typing import Dict, List, Any


def _entry(en_title: str, en_detail: str, si_title: str, si_detail: str, lang: str) -> Dict[str, str]:
    """Return a localized title/detail dict without duplicating condition checks."""
    if lang == "si":
        return {"title": si_title, "detail": si_detail}
    return {"title": en_title, "detail": en_detail}


def generate_recommendations(
    predictions: Dict[str, Dict[str, Any]],
    patient_data: Dict[str, Any],
    lang: str = "en"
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
    lang : str, default='en'
        Output language ('en' for English, 'si' for Sinhala).

    Returns
    -------
    dict
        Structured recommendations with overall summary, priority alerts, and condition-specific advisories.
    """
    lang = "si" if str(lang).lower().startswith("si") else "en"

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
            "title": "අධි රුධිර පීඩන අනතුරු ඇඟවීම" if lang == "si" else "Hypertension Warning",
            "message": (
                f"ඔබේ රුධිර පීඩනය ({systolic:.0f}/{diastolic:.0f} mmHg) හෝ පුරෝකථනය කළ අධි රුධිර පීඩන අවදානම ({hyp_score}%) ඉහළ මට්ටමක පවතී. හෘද රෝග පරීක්ෂාවක් සඳහා වෛද්‍යවරයෙකු හමුවන්න."
                if lang == "si"
                else f"Blood pressure ({systolic:.0f}/{diastolic:.0f} mmHg) or predicted hypertension risk ({hyp_score}%) is elevated. Schedule a clinical cardiovascular check."
            ),
            "severity": "high"
        })

    if glucose_fasting >= 126 or hba1c >= 6.5 or diab_level == "High":
        priority_alerts.append({
            "title": "රුධිර සීනි පාලන අවවාදය" if lang == "si" else "Glycemic Control Alert",
            "message": (
                f"නිරාහාර රුධිර සීනි ({glucose_fasting} mg/dL) හෝ HbA1c ({hba1c}%) මට්ටම පූර්ව දියවැඩියා හෝ දියවැඩියා අවදානමක් ({diab_score}%) පෙන්නුම් කරයි. වෛද්‍ය උපදෙස් ලබාගන්න."
                if lang == "si"
                else f"Fasting glucose ({glucose_fasting} mg/dL) or HbA1c ({hba1c}%) suggests pre-diabetes or diabetes risk ({diab_score}%). Seek an endocrinologist evaluation."
            ),
            "severity": "high"
        })

    if heart_level == "High":
        priority_alerts.append({
            "title": "හෘද වාහිනී අවදානම ඉහළයි" if lang == "si" else "Cardiovascular Risk Elevated",
            "message": (
                f"ඇස්තමේන්තුගත හෘද රෝග අවදානම {heart_score}% කි. සම්පූර්ණ ලිපිඩ පරීක්ෂණයක් සහ ECG පරීක්ෂාවක් සිදු කිරීම නිර්දේශ කෙරේ."
                if lang == "si"
                else f"Estimated Heart Disease risk is {heart_score}%. Comprehensive lipid assessment and ECG screening are advised."
            ),
            "severity": "high"
        })

    if smoking == "Current":
        priority_alerts.append({
            "title": "දුම්පානය නිසා අවදානම වැඩිවීම" if lang == "si" else "Smoking Risk Multiplier",
            "message": (
                "වර්තමාන දුම්පානය හෘද රෝග, ආඝාතය සහ රුධිර නාල රෝග අවදානම සැලකිය යුතු ලෙස ඉහළ නංවයි."
                if lang == "si"
                else "Current tobacco use exponentially amplifies cardiovascular, stroke, and arterial disease susceptibility."
            ),
            "severity": "medium"
        })

    # -------------------------------------------------------------
    # 2. DIETARY RECOMMENDATIONS
    # -------------------------------------------------------------
    if diab_level in ["Moderate", "High"] or glucose_fasting > 100:
        diet_recs.append(_entry(
            "Low Glycemic Index (GI) Nutrition",
            "Prioritize complex carbohydrates (steel-cut oats, quinoa, lentils) over refined grains and sugary beverages to maintain steady postprandial glucose levels.",
            "අඩු ග්ලයිසමික් දර්ශක (Low GI) ආහාර",
            "සුදු සහල් සහ සීනි අධික බීම වෙනුවට කුරක්කන්, රතු කැකුළු සහල්, ඕට්ස් සහ පරිප්පු වැනි සංකීර්ණ කාබෝහයිඩ්‍රේට් ආහාර වලට මුල්තැන දෙන්න.",
            lang
        ))
        diet_recs.append(_entry(
            "Dietary Fiber Optimization",
            "Target at least 30-35g of daily soluble and insoluble dietary fiber from legumes, cruciferous vegetables, and chia seeds.",
            "ආහාරමය තන්තු (Fiber) ප්‍රමාණය වැඩි කිරීම",
            "දිනකට එළවළු, පලා වර්ග, ඇට වර්ග සහ චියා ඇට මගින් ග්‍රෑම් 30-35ක පමණ ආහාරමය තන්තු ලබා ගැනීමට ඉලක්ක කරන්න.",
            lang
        ))

    if hyp_level in ["Moderate", "High"] or systolic > 130:
        diet_recs.append(_entry(
            "DASH Nutritional Framework",
            "Adopt the Dietary Approaches to Stop Hypertension (DASH) protocol: increase potassium-rich foods (spinach, bananas, avocados) and strictly restrict dietary sodium to < 2,000 mg/day.",
            "ලුණු අඩු DASH ආහාර රටාව",
            "පොටෑසියම් බහුල ආහාර (නිවිති, කෙසෙල්, අලිගැටපේර) වැඩි කර දිනකට ලුණු (සෝඩියම්) පරිභෝජනය 2,000 mg ට අඩුවෙන් සීමා කරන්න.",
            lang
        ))

    if chol_level in ["Moderate", "High"] or chol_total > 200:
        diet_recs.append(_entry(
            "Lipid-Lowering Healthy Fats",
            "Replace saturated and trans fats with monounsaturated and polyunsaturated fats (extra virgin olive oil, walnuts, wild salmon rich in Omega-3 fatty acids).",
            "කොලෙස්ටරෝල් අඩු කරන හිතකර මේද",
            "සංතෘප්ත මේදය සහ ගැඹුරු තෙලේ බැදපු ආහාර වෙනුවට ඔලිව් තෙල්, ආමන්ඩ්, සහ ඔමේගා-3 අඩංගු මාළු ආහාරයට එක් කරගන්න.",
            lang
        ))

    if obesity_level in ["Moderate", "High"] or bmi >= 25.0:
        diet_recs.append(_entry(
            "Caloric Density & Portion Control",
            "Maintain a sustainable caloric deficit of 300-500 kcal/day with structured meal timing and hydration (aim for 2.5L water daily).",
            "කැලරි සහ ආහාර ප්‍රමාණය පාලනය",
            "නියමිත වේලාවට ආහාර ගනිමින් දිනකට කැලරි 300-500 කින් අඩු කරගන්න. දිනකට ජලය ලීටර් 2.5ක් පමණ පානය කරන්න.",
            lang
        ))

    if not diet_recs:
        diet_recs.append(_entry(
            "Balanced Mediterranean Maintenance",
            "Continue your well-balanced dietary routine emphasizing fresh produce, lean proteins, whole grains, and antioxidant-rich berries.",
            "සමබර සෞඛ්‍ය සම්පන්න ආහාර වේල පවත්වා ගැනීම",
            "නැවුම් එළවළු, පලතුරු, ප්‍රෝටීන් සහ ධාන්‍ය වර්ග ඇතුළත් ඔබේ සමබර ආහාර පුරුදු දිගටම පවත්වා ගන්න.",
            lang
        ))

    # -------------------------------------------------------------
    # 3. PHYSICAL ACTIVITY RECOMMENDATIONS
    # -------------------------------------------------------------
    if activity_mins < 150:
        exercise_recs.append(_entry(
            "Aerobic Activity Ramp-Up",
            f"Current activity ({activity_mins} min/week) is below the WHO recommended baseline. Gradually increase to 150-300 minutes of moderate-intensity aerobic exercise (e.g., brisk walking, cycling, swimming).",
            "වායුගෝලීය (Aerobic) ව්‍යායාම වැඩි කිරීම",
            f"දැනට සතියකට ඇති ක්‍රියාකාරී කාලය ({activity_mins} මිනිත්තු) WHO නිර්දේශයට වඩා අඩුය. වේගයෙන් ඇවිදීම, බයිසිකල් පැදීම හෝ පිහිනීම සතියකට මිනිත්තු 150-300 දක්වා ක්‍රමයෙන් වැඩි කරන්න.",
            lang
        ))
    else:
        exercise_recs.append(_entry(
            "Sustain Aerobic Conditioning",
            f"Great job exceeding the baseline with {activity_mins} min/week! Maintain consistency across 4-5 sessions per week.",
            "දෛනික ව්‍යායාම අඛණ්ඩව පවත්වා ගැනීම",
            f"සතියකට මිනිත්තු {activity_mins}ක් ව්‍යායාම කිරීම ඉතා හොඳ ප්‍රගතියකි! සතියකට දින 4-5ක් මෙය අඛණ්ඩව පවත්වා ගන්න.",
            lang
        ))

    if obesity_level in ["Moderate", "High"] or diab_level in ["Moderate", "High"]:
        exercise_recs.append(_entry(
            "Progressive Resistance Training",
            "Perform resistance or strength training 2-3 times per week. Muscle tissue acts as a major glucose sink, significantly improving insulin sensitivity and resting metabolic rate.",
            "ශක්ති වර්ධක (Resistance) ව්‍යායාම",
            "සතියකට 2-3 වතාවක් මාංශ පේශි ශක්තිමත් කිරීමේ ව්‍යායාම සිදු කරන්න. එමගින් ඉන්සියුලින් සංවේදීතාව සහ පරිවෘත්තීය වේගය වැඩිදියුණු වේ.",
            lang
        ))

    if hyp_level in ["Moderate", "High"]:
        exercise_recs.append(_entry(
            "Zone-2 Cardio for Vascular Elasticity",
            "Incorporate 30 minutes of low-to-moderate continuous Zone-2 cardio 3 times weekly to promote arterial compliance and reduce vascular peripheral resistance.",
            "රුධිර පීඩනය සඳහා මධ්‍යස්ථ හෘද ව්‍යායාම",
            "රුධිර නාල වල නම්‍යශීලීතාව වැඩි කිරීමට සහ රුධිර පීඩනය පාලනයට සතියකට 3 වතාවක් මිනිත්තු 30 බැගින් මධ්‍යස්ථ වේගයෙන් ඇවිදීම සිදු කරන්න.",
            lang
        ))

    # -------------------------------------------------------------
    # 4. LIFESTYLE, SLEEP & HABITS
    # -------------------------------------------------------------
    if sleep_hrs < 7.0:
        lifestyle_recs.append(_entry(
            "Sleep Hygiene & Recovery",
            f"Sleep duration ({sleep_hrs} hours) is below recommended restorative thresholds. Aim for 7-8 hours per night; sleep deprivation triggers cortisol spikes and elevates blood pressure.",
            "ප්‍රමාණවත් නින්ද සහ විවේකය",
            f"ඔබේ නින්දේ කාලය (පැය {sleep_hrs}) ප්‍රමාණවත් නොවේ. ආතති හෝමෝන සහ රුධිර පීඩනය පාලනය සඳහා රාත්‍රියට පැය 7-8ක සුව නින්දක් ලබාගන්න.",
            lang
        ))

    if smoking == "Current":
        lifestyle_recs.append(_entry(
            "Smoking Cessation Program",
            "Consult your primary physician regarding nicotine replacement therapy (NRT) or behavioral cessation support. Cardiovascular risk drops significantly within 12 months of cessation.",
            "දුම්පානය නතර කිරීමේ වැඩසටහන",
            "දුම්පානයෙන් මිදීමට වෛද්‍ය උපදෙස් ලබාගන්න. දුම්පානය නවතා මාස 12ක් ඇතුළත හෘද රෝග අවදානම විශාල ලෙස පහළ බසී.",
            lang
        ))
    elif smoking == "Former":
        lifestyle_recs.append(_entry(
            "Maintain Smoke-Free Status",
            "Continue avoiding second-hand smoke exposure and maintain clean respiratory habits.",
            "දුම්පානයෙන් තොර ජීවිතය පවත්වා ගැනීම",
            "අක්‍රිය දුම්පානයෙන් (second-hand smoke) වැළකී පෙනහළු සෞඛ්‍යය දිගටම ආරක්ෂා කරගන්න.",
            lang
        ))

    if alcohol_units > 7:
        lifestyle_recs.append(_entry(
            "Moderate Alcohol Intake",
            f"Current consumption ({alcohol_units} drinks/week) should be moderated to reduce hepatic strain and triglyceride accumulation.",
            "මත්පැන් භාවිතය සීමා කිරීම",
            f"අක්මාවේ සෞඛ්‍යය සහ ට්‍රයිග්ලිසරයිඩ මට්ටම ආරක්ෂා කර ගැනීමට දැනට ඇති මත්පැන් පරිභෝජනය (සතියකට {alcohol_units}) අඩු කරන්න.",
            lang
        ))

    if patient_data.get("screen_time_hours_per_day", 0) > 6:
        lifestyle_recs.append(_entry(
            "Sedentary Screen-Break Protocol",
            "Implement the 50/10 rule: for every 50 minutes of seated screen time, engage in 10 minutes of standing or light mobility.",
            "තිර කාලය අතරතුර විවේක ගැනීම (50/10 නීතිය)",
            "පරිගණක හෝ දුරකථන ඉදිරියේ වාඩි වී සිටින සෑම මිනිත්තු 50කට වරක්ම මිනිත්තු 10ක් නැගිට ඇවිදින්න.",
            lang
        ))

    if not lifestyle_recs:
        lifestyle_recs.append(_entry(
            "Stress & Circadian Rhythm Alignment",
            "Maintain regular wake/sleep schedules and integrate daily mindfulness, deep breathing, or light outdoor walking.",
            "මානසික ආතතිය පාලනය සහ දෛනික රටාව",
            "නියමිත වේලාවට නිදා ගැනීම හා අවදි වීම පවත්වාගෙන යමින් දිනපතා භාවනා, ගැඹුරු හුස්ම ගැනීමේ ව්‍යායාම හෝ එළිමහන් ඇවිදීම සිදු කරන්න.",
            lang
        ))

    # -------------------------------------------------------------
    # 5. CLINICAL MONITORING & FOLLOW-UP
    # -------------------------------------------------------------
    if any(lvl == "High" for lvl in [diab_level, hyp_level, heart_level, obesity_level, chol_level]):
        medical_recs.append(_entry(
            "Comprehensive Physician Consultation",
            "One or more risk indicators are categorized as High. Schedule a clinical consultation with your primary care provider for diagnostic confirmation.",
            "වෛද්‍ය උපදෙස් ලබාගැනීම",
            "එක් අවදානම් දර්ශකයක් හෝ ඉහළ මට්ටමක පවතින බැවින් නිවැරදි රෝග විනිශ්චයක් සඳහා ඉක්මනින් වෛද්‍යවරයෙකු හමුවන්න.",
            lang
        ))
    else:
        medical_recs.append(_entry(
            "Annual Preventive Wellness Exam",
            "Continue routine annual wellness checkups including standard blood chemistry and vitals monitoring.",
            "වාර්ෂික සෞඛ්‍ය පරීක්ෂාව",
            "සාමාන්‍ය රුධිර පරීක්ෂණ සහ රුධිර පීඩන මැනීම් ඇතුළත් වාර්ෂික සෞඛ්‍ය පරීක්ෂාවන් නොකඩවා සිදු කරන්න.",
            lang
        ))

    if diab_level in ["Moderate", "High"]:
        medical_recs.append(_entry(
            "Fasting Blood Glucose & HbA1c Testing",
            "Schedule an HbA1c test every 3 to 6 months to evaluate 90-day glycemic trends.",
            "නිරාහාර රුධිර සීනි සහ HbA1c පරීක්ෂාව",
            "මාස 3ක සාමාන්‍ය රුධිර සීනි මට්ටම නිරීක්ෂණය කිරීම සඳහා සෑම මාස 3-6කට වරක් HbA1c පරීක්ෂණයක් සිදු කරන්න.",
            lang
        ))

    if chol_level in ["Moderate", "High"] or heart_level in ["Moderate", "High"]:
        medical_recs.append(_entry(
            "Complete Fasting Lipid Panel",
            "Retest Total Cholesterol, LDL-C, HDL-C, and Triglycerides to determine whether pharmacological or targeted lifestyle lipid management is needed.",
            "සම්පූර්ණ ලිපිඩ පරීක්ෂණය (Fasting Lipid Panel)",
            "කොලෙස්ටරෝල් සහ ට්‍රයිග්ලිසරයිඩ මට්ටම් නැවත පරීක්ෂා කර ඖෂධ හෝ ආහාර පාලනය අවශ්‍ය දැයි වෛද්‍යවරයා සමඟ තහවුරු කරගන්න.",
            lang
        ))

    if hyp_level in ["Moderate", "High"]:
        medical_recs.append(_entry(
            "Home Blood Pressure Log",
            "Maintain a calibrated morning and evening blood pressure log for 14 consecutive days to share with your physician.",
            "නිවසේ රුධිර පීඩන සටහන",
            "වෛද්‍යවරයා වෙත ඉදිරිපත් කිරීම සඳහා දින 14ක් පුරා උදේ සහ සවස රුධිර පීඩනය මැන සටහන් තබා ගන්න.",
            lang
        ))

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
        "lang": lang,
        "priority_alerts": priority_alerts,
        "diet": diet_recs,
        "exercise": exercise_recs,
        "lifestyle": lifestyle_recs,
        "medical": medical_recs
    }
