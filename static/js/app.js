// HealthGuard AI Client-Side Application
let riskChartInstance = null;
let currentLabels = [];
let currentScores = [];
let activeChartType = "radar";
let historyCache = {};
let currentLang = "en";
let lastRendered = null;
let lastHistoryItems = null;

function t(key) {
    const dict = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
    return dict[key] !== undefined ? dict[key] : (TRANSLATIONS.en[key] || key);
}

function setLanguage(lang) {
    currentLang = lang === "si" ? "si" : "en";
    try {
        localStorage.setItem("healthguard_lang", currentLang);
    } catch (e) {
        // Ignore storage errors
    }

    document.documentElement.lang = currentLang;
    applyTranslations();

    // Update language toggle buttons
    const btnEn = document.getElementById("btn-lang-en");
    const btnSi = document.getElementById("btn-lang-si");
    if (btnEn && btnSi) {
        if (currentLang === "en") {
            btnEn.className = "px-2.5 py-1 rounded-md font-bold bg-white text-teal-700 shadow-sm transition";
            btnSi.className = "px-2.5 py-1 rounded-md font-semibold text-slate-600 hover:text-slate-900 transition";
        } else {
            btnSi.className = "px-2.5 py-1 rounded-md font-bold bg-white text-teal-700 shadow-sm transition";
            btnEn.className = "px-2.5 py-1 rounded-md font-semibold text-slate-600 hover:text-slate-900 transition";
        }
    }

    // Refresh helper indicators
    autoCalculateBMI();
    autoCalculateWHR();

    // Re-render visible results in the newly selected language without scrolling
    if (lastRendered) {
        renderResults(lastRendered.data, lastRendered.payload, false);
    }

    // Re-render history modal list if open
    const histModal = document.getElementById("history-modal");
    if (histModal && !histModal.classList.contains("hidden") && lastHistoryItems) {
        renderHistoryItems(lastHistoryItems);
    }
}

function applyTranslations() {
    document.querySelectorAll("[data-i18n]").forEach(el => {
        const key = el.getAttribute("data-i18n");
        const translated = t(key);
        if (el.tagName === "TITLE") {
            document.title = translated;
        } else {
            el.textContent = translated;
        }
    });

    document.querySelectorAll("[data-i18n-html]").forEach(el => {
        const key = el.getAttribute("data-i18n-html");
        el.innerHTML = t(key);
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
        const key = el.getAttribute("data-i18n-placeholder");
        el.setAttribute("placeholder", t(key));
    });
}

document.addEventListener("DOMContentLoaded", () => {
    let savedLang = "en";
    try {
        savedLang = localStorage.getItem("healthguard_lang") || "en";
    } catch (e) {
        savedLang = "en";
    }
    setLanguage(savedLang);
});

// Auto-Calculate BMI from Height (cm) and Weight (kg)
function autoCalculateBMI() {
    const hEl = document.getElementById("calc_height");
    const wEl = document.getElementById("calc_weight");
    const indicator = document.getElementById("bmi-calc-indicator");
    if (!hEl || !wEl || !indicator) return;

    const h = parseFloat(hEl.value);
    const w = parseFloat(wEl.value);

    if (h > 50 && w > 10) {
        const heightM = h / 100.0;
        const bmi = (w / (heightM * heightM)).toFixed(1);
        const bmiInput = document.getElementById("input_bmi");
        bmiInput.value = bmi;
        indicator.textContent = `${t("ind_calc_bmi")} ${bmi}`;
        indicator.className = "text-xs font-bold text-teal-700";
        bmiInput.classList.add("bg-teal-50");
        setTimeout(() => bmiInput.classList.remove("bg-teal-50"), 400);
    } else {
        indicator.textContent = t("ind_enter_hw");
        indicator.className = "text-xs text-slate-500 italic";
    }
}

// Auto-Calculate Waist-to-Hip Ratio from Waist (cm) and Hip (cm)
function autoCalculateWHR() {
    const waistEl = document.getElementById("calc_waist");
    const hipEl = document.getElementById("calc_hip");
    const indicator = document.getElementById("whr-calc-indicator");
    if (!waistEl || !hipEl || !indicator) return;

    const waist = parseFloat(waistEl.value);
    const hip = parseFloat(hipEl.value);

    if (waist >= 30 && hip >= 40) {
        const whr = (waist / hip).toFixed(2);
        const whrInput = document.getElementById("input_waist_to_hip_ratio");
        whrInput.value = whr;
        indicator.textContent = `${t("ind_calc_whr")} ${whr}`;
        indicator.className = "text-xs font-bold text-teal-700";
        whrInput.classList.add("bg-teal-50");
        setTimeout(() => whrInput.classList.remove("bg-teal-50"), 400);
    } else {
        indicator.textContent = t("ind_enter_wh");
        indicator.className = "text-xs text-slate-500 italic";
    }
}

// Reset form
function resetForm() {
    document.getElementById("health-form").reset();
    document.getElementById("results-section").classList.add("hidden");
    lastRendered = null;
    document.getElementById("calc_height").value = "";
    document.getElementById("calc_weight").value = "";
    document.getElementById("bmi-calc-indicator").textContent = t("ind_enter_hw");
    document.getElementById("bmi-calc-indicator").className = "text-xs text-slate-500 italic";
    document.getElementById("calc_waist").value = "";
    document.getElementById("calc_hip").value = "";
    document.getElementById("whr-calc-indicator").textContent = t("ind_enter_wh");
    document.getElementById("whr-calc-indicator").className = "text-xs text-slate-500 italic";
    hideError();
}

function showError(msg) {
    const banner = document.getElementById("error-banner");
    const text = document.getElementById("error-message");
    text.textContent = msg;
    banner.classList.remove("hidden");
    banner.scrollIntoView({ behavior: "smooth", block: "center" });
}

function hideError() {
    const banner = document.getElementById("error-banner");
    banner.classList.add("hidden");
}

// Handle Form Submission
async function submitAssessment(event) {
    event.preventDefault();
    hideError();

    const form = document.getElementById("health-form");
    const formData = new FormData(form);
    const payload = { lang: currentLang };

    formData.forEach((value, key) => {
        if (value !== "") {
            payload[key] = value;
        }
    });

    // Client-side quick check
    if (parseFloat(payload.systolic_bp) <= parseFloat(payload.diastolic_bp)) {
        showError(t("err_bp"));
        return;
    }

    // Show Loading
    document.getElementById("loading-state").classList.remove("hidden");
    document.getElementById("results-section").classList.add("hidden");
    document.getElementById("submit-btn").disabled = true;

    try {
        const res = await fetch("/api/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (!res.ok || !data.success) {
            showError(data.error || t("err_generic"));
            return;
        }

        renderResults(data, payload, true);
    } catch (err) {
        showError(t("err_network") + err.message);
    } finally {
        document.getElementById("loading-state").classList.add("hidden");
        document.getElementById("submit-btn").disabled = false;
    }
}

// Render Results & Visualization
function renderResults(data, submittedPayload, shouldScroll = true) {
    lastRendered = { data, payload: submittedPayload };
    const { predictions, recommendations, database_record } = data;
    const resultsSection = document.getElementById("results-section");
    const dict = TRANSLATIONS[currentLang] || TRANSLATIONS.en;

    // 1. Overall Wellness Score & Status
    const wellnessVal = recommendations.wellness_score;
    document.getElementById("wellness-score-val").textContent = wellnessVal;

    const statusBadge = document.getElementById("wellness-status-badge");
    const rawStatus = recommendations.overall_status || "Optimal";
    statusBadge.textContent = (dict.statuses && dict.statuses[rawStatus]) ? dict.statuses[rawStatus] : rawStatus;
    const gauge = document.getElementById("wellness-gauge");

    if (wellnessVal >= 70) {
        statusBadge.className = "px-3 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800";
        gauge.className = "w-20 h-20 rounded-2xl flex flex-col items-center justify-center font-black text-2xl shadow-inner bg-emerald-50 text-emerald-700 border border-emerald-200";
    } else if (wellnessVal >= 45) {
        statusBadge.className = "px-3 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800";
        gauge.className = "w-20 h-20 rounded-2xl flex flex-col items-center justify-center font-black text-2xl shadow-inner bg-amber-50 text-amber-700 border border-amber-200";
    } else {
        statusBadge.className = "px-3 py-1 rounded-full text-xs font-bold bg-rose-100 text-rose-800";
        gauge.className = "w-20 h-20 rounded-2xl flex flex-col items-center justify-center font-black text-2xl shadow-inner bg-rose-50 text-rose-700 border border-rose-200";
    }

    // Database Status Tag
    const dbTag = document.getElementById("db-saved-status");
    if (database_record && database_record.is_historic) {
        const dateLabel = database_record.created_at
            ? new Date(database_record.created_at).toLocaleString()
            : "";
        dbTag.textContent = `${t("db_viewing_prefix")} (ID: ${database_record.assessment_id}${dateLabel ? " • " + dateLabel : ""})`;
    } else if (database_record && database_record.saved) {
        dbTag.textContent = `${t("db_saved_prefix")} (ID: ${database_record.assessment_id})`;
    } else {
        dbTag.textContent = t("db_offline");
    }

    // Gemini Advisor Badge
    const advBadge = document.getElementById("advisor-badge");
    if (advBadge && recommendations.source) {
        if (recommendations.source.includes("Gemini")) {
            advBadge.className = "inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-teal-100 text-teal-800";
            advBadge.innerHTML = `<i class="fa-solid fa-sparkles mr-1.5 text-teal-600"></i> ${recommendations.source}`;
        } else {
            advBadge.className = "inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-slate-100 text-slate-700";
            advBadge.innerHTML = `<i class="fa-solid fa-stethoscope mr-1.5 text-slate-500"></i> ${t("advisor_rules")}`;
        }
    }

    // Print Patient Info
    const pInfo = document.getElementById("report-patient-info");
    if (pInfo) {
        const pName = submittedPayload.patient_name || submittedPayload.patient_id || t("patient_anon");
        const localizedGender =
            submittedPayload.gender === "Male" ? t("opt_male") :
            submittedPayload.gender === "Female" ? t("opt_female") :
            submittedPayload.gender === "Other" ? t("opt_other") : submittedPayload.gender;
        pInfo.textContent = `${t("lbl_patient")}: ${pName} | ${t("lbl_age_short")}: ${submittedPayload.Age} | ${t("lbl_gender_short")}: ${localizedGender}`;
    }

    // 2. Priority Alerts
    const alertsBox = document.getElementById("priority-alerts-container");
    alertsBox.innerHTML = "";
    if (recommendations.priority_alerts && recommendations.priority_alerts.length > 0) {
        recommendations.priority_alerts.forEach(alert => {
            const isHigh = alert.severity === "high";
            const alertDiv = document.createElement("div");
            alertDiv.className = `p-3.5 rounded-xl border text-xs flex items-start space-x-2.5 ${
                isHigh ? "bg-rose-50 border-rose-200 text-rose-900" : "bg-amber-50 border-amber-200 text-amber-900"
            }`;
            alertDiv.innerHTML = `
                <i class="fa-solid fa-triangle-exclamation mt-0.5 ${isHigh ? "text-rose-600" : "text-amber-600"}"></i>
                <div>
                    <strong class="font-bold"></strong>
                    <span></span>
                </div>
            `;
            alertDiv.querySelector("strong").textContent = `${alert.title}: `;
            alertDiv.querySelector("span").textContent = alert.message;
            alertsBox.appendChild(alertDiv);
        });
    }

    // 3. Condition Risk Cards
    const cardsContainer = document.getElementById("condition-cards");
    cardsContainer.innerHTML = "";
    const chartLabels = [];
    const chartScores = [];

    const iconMap = {
        "Diabetes": "fa-syringe",
        "Hypertension": "fa-heart-circle-bolt",
        "Heart Disease": "fa-heart",
        "Obesity": "fa-weight-scale",
        "Cholesterol": "fa-droplet"
    };

    Object.values(predictions).forEach(p => {
        const displayName = (dict.conditions && dict.conditions[p.name]) ? dict.conditions[p.name] : p.name;
        const displayLevel = (dict.levels && dict.levels[p.level]) ? dict.levels[p.level] : p.level;
        chartLabels.push(displayName);
        chartScores.push(p.score);

        let badgeClass = "bg-emerald-100 text-emerald-800 border-emerald-200";
        let barClass = "bg-emerald-500";
        if (p.level === "Moderate") {
            badgeClass = "bg-amber-100 text-amber-800 border-amber-200";
            barClass = "bg-amber-500";
        } else if (p.level === "High") {
            badgeClass = "bg-rose-100 text-rose-800 border-rose-200";
            barClass = "bg-rose-500";
        }

        const icon = iconMap[p.name] || "fa-chart-line";

        const card = document.createElement("div");
        card.className = "p-4 rounded-xl bg-slate-50 border border-slate-200 hover:border-slate-300 transition";
        card.innerHTML = `
            <div class="flex items-center justify-between mb-2">
                <div class="flex items-center space-x-2.5">
                    <div class="w-7 h-7 rounded-lg bg-white border border-slate-200 flex items-center justify-center text-teal-600 text-xs">
                        <i class="fa-solid ${icon}"></i>
                    </div>
                    <span class="font-bold text-sm text-slate-800">${displayName}</span>
                </div>
                <div class="flex items-center space-x-2">
                    <span class="text-sm font-extrabold text-slate-900">${p.score}%</span>
                    <span class="px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${badgeClass}">${displayLevel}</span>
                </div>
            </div>
            <!-- Progress Bar -->
            <div class="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                <div class="${barClass} h-2 rounded-full transition-all duration-700" style="width: ${p.score}%"></div>
            </div>
        `;
        cardsContainer.appendChild(card);
    });

    // 4. Render Chart
    renderChart(chartLabels, chartScores, activeChartType);

    // 5. Populate Recommendations Lists
    populateList("diet-recs-list", recommendations.diet || []);
    populateList("exercise-recs-list", recommendations.exercise || []);
    populateList("lifestyle-recs-list", recommendations.lifestyle || []);
    populateList("medical-recs-list", recommendations.medical || []);

    // Display results section & scroll if triggered by submit/view
    resultsSection.classList.remove("hidden");
    if (shouldScroll) {
        resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }
}

function populateList(elementId, items) {
    const list = document.getElementById(elementId);
    list.innerHTML = "";
    items.forEach(item => {
        const li = document.createElement("li");
        li.className = "flex items-start space-x-2";
        li.innerHTML = `
            <i class="fa-solid fa-circle-check text-teal-600 mt-1 flex-shrink-0 text-[10px]"></i>
            <div>
                <strong class="font-semibold text-slate-800"></strong>
                <span class="text-slate-600"></span>
            </div>
        `;
        li.querySelector("strong").textContent = `${item.title}: `;
        li.querySelector("span").textContent = item.detail;
        list.appendChild(li);
    });
}

function switchChartType(type) {
    if (activeChartType === type) return;
    activeChartType = type;

    const btnRadar = document.getElementById("btn-chart-radar");
    const btnBar = document.getElementById("btn-chart-bar");

    if (type === "radar") {
        btnRadar.className = "px-2.5 py-1 rounded-md font-semibold bg-white text-teal-700 shadow-sm transition";
        btnBar.className = "px-2.5 py-1 rounded-md font-semibold text-slate-600 hover:text-slate-900 transition";
    } else {
        btnBar.className = "px-2.5 py-1 rounded-md font-semibold bg-white text-teal-700 shadow-sm transition";
        btnRadar.className = "px-2.5 py-1 rounded-md font-semibold text-slate-600 hover:text-slate-900 transition";
    }

    if (currentLabels.length > 0) {
        renderChart(currentLabels, currentScores, activeChartType);
    }
}

function renderChart(labels, scores, type = "radar") {
    currentLabels = labels;
    currentScores = scores;
    activeChartType = type;

    const ctx = document.getElementById("riskChart").getContext("2d");
    if (riskChartInstance) {
        riskChartInstance.destroy();
    }

    if (type === "radar") {
        riskChartInstance = new Chart(ctx, {
            type: "radar",
            data: {
                labels: labels,
                datasets: [{
                    label: t("chart_label"),
                    data: scores,
                    backgroundColor: "rgba(13, 148, 136, 0.2)",
                    borderColor: "#0d9488",
                    pointBackgroundColor: "#0f766e",
                    pointBorderColor: "#fff",
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        angleLines: { color: "#e2e8f0" },
                        grid: { color: "#e2e8f0" },
                        suggestedMin: 0,
                        suggestedMax: 100,
                        ticks: { stepSize: 20, font: { size: 10 } },
                        pointLabels: { font: { size: 11, weight: "bold" }, color: "#334155" }
                    }
                },
                plugins: { legend: { display: false } }
            }
        });
    } else {
        const backgroundColors = scores.map(s => {
            if (s >= 65) return "#f43f5e";
            if (s >= 35) return "#f59e0b";
            return "#10b981";
        });

        riskChartInstance = new Chart(ctx, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: t("chart_label"),
                    data: scores,
                    backgroundColor: backgroundColors,
                    borderRadius: 6
                }]
            },
            options: {
                indexAxis: "y",
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        min: 0,
                        max: 100,
                        grid: { color: "#f1f5f9" },
                        ticks: { callback: val => val + "%", font: { size: 10 } }
                    },
                    y: {
                        grid: { display: false },
                        ticks: { font: { size: 11, weight: "bold" }, color: "#334155" }
                    }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: { callbacks: { label: c => ` ${t("chart_label")}: ${c.parsed.x}%` } }
                }
            }
        });
    }
}

function prepareAndPrint() {
    const reportDate = document.getElementById("report-date");
    if (reportDate) {
        const now = new Date();
        reportDate.textContent = `${now.toLocaleDateString()} • ${now.toLocaleTimeString()}`;
    }
    window.print();
}

// History Modal Logic
function openHistoryModal() {
    document.getElementById("history-modal").classList.remove("hidden");
    loadRecentHistory();
}

function closeHistoryModal() {
    document.getElementById("history-modal").classList.add("hidden");
}

async function loadRecentHistory() {
    const list = document.getElementById("history-content-list");
    lastHistoryItems = null;
    list.innerHTML = `<p class="text-center py-4 text-slate-400"><i class="fa-solid fa-spinner fa-spin mr-1"></i> ${t("hist_loading")}</p>`;

    try {
        const res = await fetch("/api/recent-assessments");
        const json = await res.json();
        if (json.assessments && json.assessments.length > 0) {
            renderHistoryItems(json.assessments);
        } else {
            list.innerHTML = `<p class="text-center py-6 text-slate-400 italic">${t("hist_empty")}</p>`;
        }
    } catch (e) {
        list.innerHTML = `<p class="text-center py-4 text-rose-500">${t("err_network")}${e.message}</p>`;
    }
}

async function searchPatientHistory() {
    const pid = document.getElementById("history-patient-search").value.trim();
    if (!pid) return loadRecentHistory();

    const list = document.getElementById("history-content-list");
    lastHistoryItems = null;
    list.innerHTML = `<p class="text-center py-4 text-slate-400"><i class="fa-solid fa-spinner fa-spin mr-1"></i> ${t("hist_searching")} ${pid}...</p>`;

    try {
        const res = await fetch(`/api/history/${encodeURIComponent(pid)}`);
        const json = await res.json();
        if (json.history && json.history.length > 0) {
            renderHistoryItems(json.history);
        } else {
            list.innerHTML = "";
            const emptyP = document.createElement("p");
            emptyP.className = "text-center py-6 text-slate-400 italic";
            emptyP.textContent = `${t("hist_not_found")} `;
            const pidStrong = document.createElement("strong");
            pidStrong.textContent = pid;
            emptyP.appendChild(pidStrong);
            list.appendChild(emptyP);
        }
    } catch (e) {
        list.innerHTML = `<p class="text-center py-4 text-rose-500">${t("err_network")}${e.message}</p>`;
    }
}

function renderHistoryItems(items) {
    lastHistoryItems = items;
    const list = document.getElementById("history-content-list");
    const dict = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
    list.innerHTML = "";

    items.forEach(doc => {
        if (doc.assessment_id) {
            historyCache[doc.assessment_id] = doc;
        }

        const itemDiv = document.createElement("div");
        itemDiv.className = "p-3 rounded-xl border border-slate-200 bg-slate-50 flex items-center justify-between gap-3";

        const infoDiv = document.createElement("div");
        const titleRow = document.createElement("div");
        const nameStrong = document.createElement("strong");
        nameStrong.className = "font-bold text-slate-900";
        nameStrong.textContent = doc.patient_name
            ? `${doc.patient_name} (${doc.patient_id})`
            : doc.patient_id;

        const dateSpan = document.createElement("span");
        dateSpan.className = "text-slate-500 text-[11px] ml-2";
        const dateStr = doc.created_at ? new Date(doc.created_at).toLocaleString() : "";
        dateSpan.textContent = dateStr ? `(${dateStr})` : "";

        titleRow.appendChild(nameStrong);
        titleRow.appendChild(dateSpan);

        const rawStatus = doc.overall_status || "Optimal";
        const dispStatus = (dict.statuses && dict.statuses[rawStatus]) ? dict.statuses[rawStatus] : rawStatus;
        const metaP = document.createElement("p");
        metaP.className = "text-[11px] text-slate-600 mt-0.5";
        metaP.textContent = `${t("lbl_status")}: ${dispStatus} • ${t("lbl_wellness_short")}: ${doc.wellness_score ?? 0}%`;

        infoDiv.appendChild(titleRow);
        infoDiv.appendChild(metaP);

        const viewBtn = document.createElement("button");
        viewBtn.type = "button";
        viewBtn.className = "px-3 py-1.5 text-[11px] font-semibold rounded-lg bg-teal-50 text-teal-700 hover:bg-teal-100 border border-teal-200 transition flex-shrink-0";
        viewBtn.textContent = t("hist_btn_view");
        viewBtn.addEventListener("click", () => loadHistoricAssessment(doc.assessment_id));

        itemDiv.appendChild(infoDiv);
        itemDiv.appendChild(viewBtn);
        list.appendChild(itemDiv);
    });
}

async function loadHistoricAssessment(aid) {
    let doc = historyCache[aid];

    if (!doc) {
        try {
            const res = await fetch(`/api/assessment/${encodeURIComponent(aid)}`);
            const json = await res.json();
            if (res.ok && json.success) {
                doc = json.assessment;
            }
        } catch (err) {
            showError(t("err_hist_load") + err.message);
            closeHistoryModal();
            return;
        }
    }

    if (!doc) {
        showError(t("err_hist_missing"));
        closeHistoryModal();
        return;
    }

    // 1. Populate patient identity fields
    const pidEl = document.getElementById("input_patient_id");
    const pnameEl = document.getElementById("input_patient_name");
    const pemailEl = document.getElementById("input_patient_email");
    if (pidEl) pidEl.value = doc.patient_id || "";
    if (pnameEl) pnameEl.value = doc.patient_name || "";
    if (pemailEl) pemailEl.value = doc.patient_email || "";

    // 2. Populate form inputs with saved biomarkers
    const biomarkers = doc.raw_biomarkers || {};
    for (const [field, val] of Object.entries(biomarkers)) {
        const input = document.getElementById(`input_${field}`);
        if (input && val !== undefined && val !== null) {
            input.value = val;
        }
    }

    // 3. Reset helper calculator fields to avoid stale values
    ["calc_height", "calc_weight", "calc_waist", "calc_hip"].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.value = "";
    });
    autoCalculateBMI();
    autoCalculateWHR();

    hideError();
    closeHistoryModal();

    // 4. Render saved predictions, chart, and recommendations
    renderResults(
        {
            predictions: doc.predictions || {},
            recommendations: doc.recommendations || {},
            database_record: {
                saved: true,
                is_historic: true,
                assessment_id: doc.assessment_id,
                patient_id: doc.patient_id,
                created_at: doc.created_at
            }
        },
        {
            ...biomarkers,
            patient_id: doc.patient_id,
            patient_name: doc.patient_name
        },
        true
    );
}
