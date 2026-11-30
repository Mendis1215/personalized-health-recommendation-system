// HealthGuard AI Client-Side Application
let currentPresets = {};
let riskChartInstance = null;

document.addEventListener("DOMContentLoaded", async () => {
    // 1. Fetch Presets
    try {
        const res = await fetch("/api/presets");
        const json = await res.json();
        if (json.success) {
            currentPresets = json.presets;
        }
    } catch (err) {
        console.error("Failed to load presets:", err);
    }

    // 2. Check System Health
    try {
        const res = await fetch("/health");
        const data = await res.json();
        const badge = document.getElementById("system-badge");
        if (badge && data.status !== "ready") {
            badge.className = "inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-rose-100 text-rose-800";
            badge.innerHTML = `<span class="w-2 h-2 mr-1.5 rounded-full bg-rose-500"></span> Engine Offline`;
        }
    } catch (err) {
        console.warn("Unable to reach /health:", err);
    }
});

// Load demographic and biomarker preset into form
function loadPreset(key) {
    if (!currentPresets[key]) return;
    const data = currentPresets[key].data;
    
    for (const [field, val] of Object.entries(data)) {
        const input = document.getElementById(`input_${field}`);
        if (input) {
            input.value = val;
            // Highlight change animation
            input.classList.add("bg-teal-50");
            setTimeout(() => input.classList.remove("bg-teal-50"), 400);
        }
    }
    hideError();
}

// Reset form
function resetForm() {
    document.getElementById("health-form").reset();
    document.getElementById("results-section").classList.add("hidden");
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
    const payload = {};

    formData.forEach((value, key) => {
        payload[key] = value;
    });

    // Client-side quick check
    if (parseFloat(payload.systolic_bp) <= parseFloat(payload.diastolic_bp)) {
        showError("Systolic Blood Pressure must be strictly greater than Diastolic Blood Pressure.");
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
            showError(data.error || "An error occurred during risk evaluation.");
            return;
        }

        renderResults(data);
    } catch (err) {
        showError("Network or server connection error: " + err.message);
    } finally {
        document.getElementById("loading-state").classList.add("hidden");
        document.getElementById("submit-btn").disabled = false;
    }
}

// Render Results & Visualization
function renderResults(data) {
    const { predictions, recommendations } = data;
    const resultsSection = document.getElementById("results-section");

    // 1. Overall Wellness Score & Status
    const wellnessVal = recommendations.wellness_score;
    document.getElementById("wellness-score-val").textContent = wellnessVal;

    const statusBadge = document.getElementById("wellness-status-badge");
    statusBadge.textContent = recommendations.overall_status;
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

    // 2. Priority Alerts
    const alertsBox = document.getElementById("priority-alerts-container");
    alertsBox.innerHTML = "";
    if (recommendations.priority_alerts.length > 0) {
        recommendations.priority_alerts.forEach(alert => {
            const isHigh = alert.severity === "high";
            const alertDiv = document.createElement("div");
            alertDiv.className = `p-3.5 rounded-xl border text-xs flex items-start space-x-2.5 ${
                isHigh ? "bg-rose-50 border-rose-200 text-rose-900" : "bg-amber-50 border-amber-200 text-amber-900"
            }`;
            alertDiv.innerHTML = `
                <i class="fa-solid fa-triangle-exclamation mt-0.5 ${isHigh ? "text-rose-600" : "text-amber-600"}"></i>
                <div>
                    <strong class="font-bold">${alert.title}:</strong>
                    <span>${alert.message}</span>
                </div>
            `;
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
        chartLabels.push(p.name);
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
                    <span class="font-bold text-sm text-slate-800">${p.name}</span>
                </div>
                <div class="flex items-center space-x-2">
                    <span class="text-sm font-extrabold text-slate-900">${p.score}%</span>
                    <span class="px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${badgeClass}">${p.level}</span>
                </div>
            </div>
            <!-- Progress Bar -->
            <div class="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                <div class="${barClass} h-2 rounded-full transition-all duration-700" style="width: ${p.score}%"></div>
            </div>
        `;
        cardsContainer.appendChild(card);
    });

    // 4. Render Radar / Polar Chart
    renderChart(chartLabels, chartScores);

    // 5. Populate Recommendations Lists
    populateList("diet-recs-list", recommendations.diet);
    populateList("exercise-recs-list", recommendations.exercise);
    populateList("lifestyle-recs-list", recommendations.lifestyle);
    populateList("medical-recs-list", recommendations.medical);

    // Display results section & scroll
    resultsSection.classList.remove("hidden");
    resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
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
                <strong class="font-semibold text-slate-800">${item.title}:</strong>
                <span class="text-slate-600">${item.detail}</span>
            </div>
        `;
        list.appendChild(li);
    });
}

let currentLabels = [];
let currentScores = [];
let activeChartType = "radar";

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

function prepareAndPrint() {
    const reportDate = document.getElementById("report-date");
    if (reportDate) {
        const now = new Date();
        reportDate.textContent = `Generated: ${now.toLocaleDateString()} at ${now.toLocaleTimeString()}`;
    }
    window.print();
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
                    label: "Risk Score (%)",
                    data: scores,
                    backgroundColor: "rgba(13, 148, 136, 0.2)",
                    borderColor: "#0d9488",
                    pointBackgroundColor: "#0f766e",
                    pointBorderColor: "#fff",
                    pointHoverBackgroundColor: "#fff",
                    pointHoverBorderColor: "#0f766e",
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
                        ticks: {
                            stepSize: 20,
                            font: { size: 10 }
                        },
                        pointLabels: {
                            font: { size: 11, weight: "bold" },
                            color: "#334155"
                        }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    } else {
        // Horizontal bar chart
        const backgroundColors = scores.map(s => {
            if (s >= 65) return "#f43f5e"; // rose
            if (s >= 35) return "#f59e0b"; // amber
            return "#10b981"; // emerald
        });

        riskChartInstance = new Chart(ctx, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: "Predicted Risk (%)",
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
                        ticks: {
                            callback: val => val + "%",
                            font: { size: 10 }
                        }
                    },
                    y: {
                        grid: { display: false },
                        ticks: {
                            font: { size: 11, weight: "bold" },
                            color: "#334155"
                        }
                    }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: context => ` Risk Score: ${context.parsed.x}%`
                        }
                    }
                }
            }
        });
    }
}
