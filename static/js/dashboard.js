/* ============================================================
   LOCUSTGUARD — DASHBOARD (Future Outlook + Live Forecast + History)
   ============================================================ */

(function () {
    const regionSelect = document.getElementById("dashboardRegion");
    if (!regionSelect) return;

    const currentRegion = regionSelect.value;

    const gridColor = "rgba(134, 239, 172, 0.12)";
    const tickColor = "#98b5a4";

    function baseOptions(yTitle, maxY) {
        return {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            plugins: {
                legend: { labels: { color: "#d7eee0" } },
            },
            scales: {
                x: { ticks: { color: tickColor }, grid: { color: gridColor } },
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

    // 1. 12-Month Future Outbreak Outlook Chart
    const outlookCanvas = document.getElementById("outlookChart");
    if (outlookCanvas && typeof Chart !== "undefined" && Array.isArray(window.OUTLOOK_DATA)) {
        const labels = window.OUTLOOK_DATA.map((d) => d.label);
        const blended = window.OUTLOOK_DATA.map((d) => d.probability);
        const regional = window.OUTLOOK_DATA.map((d) => d.regional_probability);
        const belt = window.OUTLOOK_DATA.map((d) => d.belt_probability);

        new Chart(outlookCanvas, {
            type: "line",
            data: {
                labels,
                datasets: [
                    {
                        label: "Combined Risk (%)",
                        data: blended,
                        borderColor: "#4ade80",
                        backgroundColor: "rgba(74, 222, 128, 0.18)",
                        borderWidth: 3,
                        fill: true,
                        tension: 0.36,
                        pointRadius: 4,
                    },
                    {
                        label: "Regional Ensemble (%)",
                        data: regional,
                        borderColor: "#22d3ee",
                        borderWidth: 2,
                        borderDash: [5, 4],
                        fill: false,
                        tension: 0.36,
                        pointRadius: 3,
                    },
                    {
                        label: "GLAD42 Belt Ensemble (%)",
                        data: belt,
                        borderColor: "#f59e0b",
                        borderWidth: 2,
                        borderDash: [3, 4],
                        fill: false,
                        tension: 0.36,
                        pointRadius: 3,
                    },
                ],
            },
            options: baseOptions("Outbreak Probability (%)", 100),
        });
    }

    // 2. Live 7-Day Rolling Forecast & Dual-Model Risk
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
            if (cityEl) cityEl.textContent = `${data.city} · ${data.data_source.includes("Live") ? "Live" : "Baseline"}`;

            const first = data.forecast[0];
            if (first && tempEl) tempEl.textContent = first.temp_mean !== null ? `${first.temp_mean.toFixed(1)} °C` : "--";
            if (first && rainEl) rainEl.textContent = first.precipitation !== null ? `${first.precipitation.toFixed(1)} mm` : "--";

            if (tbody) {
                tbody.innerHTML = "";
                for (const day of data.forecast) {
                    const level = String(day.ml_risk_level || "Low").toLowerCase();
                    const cls = level.includes("high")
                        ? "badge-high"
                        : level.includes("moderate")
                        ? "badge-moderate"
                        : "badge-low";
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
                        <td><span class="badge ${cls}">${day.ml_risk_level} Risk</span></td>
                    `;
                    tbody.appendChild(tr);
                }
            }
        } catch (err) {
            if (statusEl) statusEl.textContent = `Forecast error: ${err.message}`;
            if (tbody) tbody.innerHTML = `<tr><td colspan="8">Unable to load forecast.</td></tr>`;
        }
    }

    loadLiveForecast(currentRegion);

    // 3. Historical Weather Explorer (1985-2020)
    const histYear = document.getElementById("histYear");
    const histMetric = document.getElementById("histMetric");
    const histCanvas = document.getElementById("histChart");
    const histMsg = document.getElementById("histMessage");
    let histChart = null;

    const metricMeta = {
        temperature: { label: "Temperature (°C)", color: "#f59e0b" },
        rainfall: { label: "Rainfall (mm)", color: "#22d3ee" },
        humidity: { label: "Humidity (%)", color: "#4ade80" },
        wind: { label: "Max Wind (km/h)", color: "#a78bfa" },
    };

    async function loadHistory() {
        if (!histCanvas || typeof Chart === "undefined") return;
        const year = histYear ? histYear.value : "2020";
        const metric = histMetric ? histMetric.value : "temperature";
        if (histMsg) {
            histMsg.textContent = "Loading historical data...";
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
                        backgroundColor: metric === "rainfall" ? "rgba(34, 211, 238, 0.45)" : `${meta.color}22`,
                        borderWidth: 2,
                        tension: 0.3,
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
