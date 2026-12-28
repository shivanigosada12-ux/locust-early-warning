/* =====================================================================
   LOCUSTGUARD — DASHBOARD CHARTS & FORECAST LOADER
   Light editorial / meteorological styling
   ===================================================================== */

(function () {
    const regionSelect = document.getElementById("dashboardRegion");
    if (!regionSelect) return;

    const currentRegion = regionSelect.value;
    const gridColor = "#e6ebe4";
    const tickColor = "#55645b";
    const legendColor = "#2c3b32";

    function baseOptions(yTitle, maxY) {
        return {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            plugins: {
                legend: {
                    labels: {
                        color: legendColor,
                        boxWidth: 12,
                        usePointStyle: true,
                        pointStyle: "line",
                    },
                },
                tooltip: {
                    backgroundColor: "#163728",
                    titleColor: "#ffffff",
                    bodyColor: "#e8eee8",
                    padding: 10,
                    cornerRadius: 6,
                },
            },
            scales: {
                x: {
                    ticks: { color: tickColor },
                    grid: { display: false },
                },
                y: {
                    min: 0,
                    max: maxY,
                    title: { display: true, text: yTitle, color: tickColor },
                    ticks: { color: tickColor },
                    grid: { color: gridColor },
                },
            },
        };
    }

    // 1. 12-Month Outbreak Outlook Chart with natural forest gradient fill
    const outlookCanvas = document.getElementById("outlookChart");
    if (outlookCanvas && typeof Chart !== "undefined" && Array.isArray(window.OUTLOOK_DATA)) {
        const ctx = outlookCanvas.getContext("2d");
        const grad = ctx.createLinearGradient(0, 0, 0, 280);
        grad.addColorStop(0, "rgba(29, 107, 66, 0.28)");
        grad.addColorStop(1, "rgba(29, 107, 66, 0.02)");

        new Chart(outlookCanvas, {
            type: "line",
            data: {
                labels: window.OUTLOOK_DATA.map((d) => d.label),
                datasets: [
                    {
                        label: "Combined Risk (%)",
                        data: window.OUTLOOK_DATA.map((d) => d.probability),
                        borderColor: "#1d6b42",
                        backgroundColor: grad,
                        borderWidth: 2.5,
                        fill: true,
                        tension: 0.32,
                        pointRadius: 3.5,
                        pointBackgroundColor: "#1d6b42",
                    },
                    {
                        label: "Regional Ensemble (%)",
                        data: window.OUTLOOK_DATA.map((d) => d.regional_probability),
                        borderColor: "#1d5b79",
                        borderWidth: 1.8,
                        borderDash: [5, 4],
                        fill: false,
                        tension: 0.32,
                        pointRadius: 2.5,
                    },
                    {
                        label: "GLAD42 Belt Ensemble (%)",
                        data: window.OUTLOOK_DATA.map((d) => d.belt_probability),
                        borderColor: "#b87414",
                        borderWidth: 1.8,
                        borderDash: [3, 4],
                        fill: false,
                        tension: 0.32,
                        pointRadius: 2.5,
                    },
                ],
            },
            options: baseOptions("Probability (%)", 100),
        });
    }

    // 2. 7-Day Rolling Forecast Table
    async function loadLiveForecast(region) {
        const statusEl = document.getElementById("liveForecastStatus");
        const tbody = document.getElementById("liveForecastBody");
        const tempEl = document.getElementById("liveTemp");
        const rainEl = document.getElementById("liveRain");
        const cityEl = document.getElementById("liveCity");

        try {
            const res = await fetch(`/future-risk/${encodeURIComponent(region)}`);
            const data = await res.json();
            if (!res.ok || data.status !== "success") {
                throw new Error(data.message || "Unable to load forecast");
            }

            if (statusEl) statusEl.textContent = `${data.city}, ${data.region} — ${data.data_source}`;
            if (cityEl) cityEl.textContent = `${data.city} · ${data.data_source.includes("Live") ? "Open-Meteo live" : "Climatology baseline"}`;

            const first = data.forecast[0];
            if (first && tempEl) tempEl.textContent = first.temp_mean !== null ? `${first.temp_mean.toFixed(1)} °C` : "-- °C";
            if (first && rainEl) rainEl.textContent = first.precipitation !== null ? `${first.precipitation.toFixed(1)} mm` : "-- mm";

            if (tbody) {
                tbody.innerHTML = "";
                for (const day of data.forecast) {
                    const level = String(day.ml_risk_level || "Low").toLowerCase();
                    const cls = level.includes("high")
                        ? "status-high"
                        : level.includes("moderate")
                        ? "status-moderate"
                        : "status-low";
                    const fmt = (v, d = 1) =>
                        v === null || v === undefined || !Number.isFinite(Number(v)) ? "--" : Number(v).toFixed(d);

                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td><strong>${day.date}</strong></td>
                        <td>${fmt(day.temp_mean)} °C</td>
                        <td>${fmt(day.humidity)} %</td>
                        <td>${fmt(day.precipitation)} mm</td>
                        <td>${fmt(day.wind_speed_max)} km/h</td>
                        <td>${fmt(day.soil_moisture, 3)}</td>
                        <td><strong>${fmt(day.locust_probability)}%</strong></td>
                        <td><span class="status-tag ${cls}">${day.ml_risk_level} Risk</span></td>
                    `;
                    tbody.appendChild(tr);
                }
            }
        } catch (err) {
            if (statusEl) statusEl.textContent = `Forecast unavailable: ${err.message}`;
            if (tbody) tbody.innerHTML = `<tr><td colspan="8">Unable to load forecast.</td></tr>`;
        }
    }

    loadLiveForecast(currentRegion);

    // 3. Historical Weather Archive (1985–2020)
    const histYear = document.getElementById("histYear");
    const histMetric = document.getElementById("histMetric");
    const histCanvas = document.getElementById("histChart");
    const histMsg = document.getElementById("histMessage");
    let histChart = null;

    const metricMeta = {
        temperature: { label: "Temperature (°C)", color: "#b87414", fill: "rgba(184, 116, 20, 0.14)" },
        rainfall: { label: "Rainfall (mm)", color: "#1d5b79", fill: "rgba(29, 91, 121, 0.65)" },
        humidity: { label: "Humidity (%)", color: "#1d6b42", fill: "rgba(29, 107, 66, 0.14)" },
        wind: { label: "Max Wind (km/h)", color: "#5f527f", fill: "rgba(95, 82, 127, 0.14)" },
    };

    async function loadHistory() {
        if (!histCanvas || typeof Chart === "undefined") return;
        const year = histYear ? histYear.value : "2020";
        const metric = histMetric ? histMetric.value : "temperature";
        if (histMsg) {
            histMsg.textContent = "Loading climate records...";
            histMsg.style.display = "flex";
        }
        try {
            const res = await fetch(
                `/historical-weather?location=${encodeURIComponent(currentRegion)}&year=${encodeURIComponent(year)}&metric=${encodeURIComponent(metric)}`
            );
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || "Failed to load");

            const meta = metricMeta[metric] || metricMeta.temperature;
            if (histChart) histChart.destroy();
            histChart = new Chart(histCanvas, {
                type: metric === "rainfall" ? "bar" : "line",
                data: {
                    labels: data.labels,
                    datasets: [{
                        label: `${meta.label} — ${currentRegion} (${year === "all" ? "1985–2020" : year})`,
                        data: data.values,
                        borderColor: meta.color,
                        backgroundColor: meta.fill,
                        borderWidth: metric === "rainfall" ? 0 : 2,
                        tension: 0.25,
                        fill: metric !== "rainfall",
                        pointRadius: year === "all" ? 0 : 3,
                    }],
                },
                options: baseOptions(meta.label, undefined),
            });
            if (histMsg) histMsg.style.display = "none";
        } catch (err) {
            if (histMsg) {
                histMsg.textContent = `Error: ${err.message}`;
                histMsg.style.display = "flex";
            }
        }
    }

    if (histYear) histYear.addEventListener("change", loadHistory);
    if (histMetric) histMetric.addEventListener("change", loadHistory);
    loadHistory();
})();
