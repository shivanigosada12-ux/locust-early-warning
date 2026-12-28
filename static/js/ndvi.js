const locationFilter = document.getElementById("location");
const yearFilter = document.getElementById("year");
const filterDescription = document.getElementById("filterDescription");
const chartMessage = document.getElementById("chartMessage");
const chartCanvas = document.getElementById("ndviChart");
const ndviMapFrame = document.getElementById("ndviMapFrame");

const ndviCtx = chartCanvas.getContext("2d");
const ndviGrad = ndviCtx.createLinearGradient(0, 0, 0, 280);
ndviGrad.addColorStop(0, "rgba(29, 107, 66, 0.28)");
ndviGrad.addColorStop(1, "rgba(29, 107, 66, 0.02)");

const ndviChart = new Chart(chartCanvas, {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "Average NDVI",
            data: [],
            borderColor: "#1d6b42",
            backgroundColor: ndviGrad,
            borderWidth: 2.4,
            tension: 0.3,
            fill: true,
            spanGaps: false,
            pointRadius: 3.5,
            pointBackgroundColor: "#1d6b42",
        }],
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            y: {
                min: 0,
                max: 0.9,
                title: { display: true, text: "NDVI Value", color: "#55645b" },
                ticks: { color: "#55645b" },
                grid: { color: "#e6ebe4" },
            },
            x: {
                title: { display: true, text: "Month", color: "#55645b" },
                ticks: { color: "#55645b" },
                grid: { display: false },
            },
        },
        plugins: {
            legend: { labels: { color: "#2c3b32" } },
            tooltip: {
                backgroundColor: "#163728",
                titleColor: "#ffffff",
                bodyColor: "#e8eee8",
                padding: 10,
                cornerRadius: 6,
            },
        },
    },
});

async function updateNDVIPage() {
    const location = locationFilter.value;
    const year = yearFilter.value;

    if (ndviMapFrame) {
        ndviMapFrame.src = `/map?location=${encodeURIComponent(location)}&year=${encodeURIComponent(year)}`;
    }

    const yearText = year === "all" ? "all available years (2019–2023)" : year;
    filterDescription.textContent = `Showing ${location}, ${yearText}.`;
    chartMessage.textContent = "Loading NDVI data...";
    chartMessage.style.display = "flex";

    try {
        const response = await fetch(
            `/ndvi-data?location=${encodeURIComponent(location)}&year=${encodeURIComponent(year)}`
        );
        if (!response.ok) throw new Error("Unable to load NDVI data");

        const data = await response.json();
        const monthNames = [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
        ];

        ndviChart.data.labels = monthNames;
        ndviChart.data.datasets[0].data = data.values;
        ndviChart.data.datasets[0].label = `Average NDVI — ${location} (${year === "all" ? "2019–2023" : year})`;
        ndviChart.update();

        const validValues = data.values.filter((v) => v !== null && v !== undefined);
        const avg = validValues.length ? validValues.reduce((s, v) => s + v, 0) / validValues.length : null;
        const min = validValues.length ? Math.min(...validValues) : null;
        const max = validValues.length ? Math.max(...validValues) : null;

        document.getElementById("averageNDVI").textContent = avg !== null ? avg.toFixed(4) : "--";
        document.getElementById("minimumNDVI").textContent = min !== null ? min.toFixed(4) : "--";
        document.getElementById("maximumNDVI").textContent = max !== null ? max.toFixed(4) : "--";
        document.getElementById("ndviRecords").textContent = `${validValues.length} / 12`;
        chartMessage.style.display = "none";
    } catch (error) {
        chartMessage.textContent = "Unable to load NDVI data. Please try again.";
        chartMessage.style.display = "flex";
        console.error("NDVI Error:", error);
    }
}

locationFilter.addEventListener("change", updateNDVIPage);
yearFilter.addEventListener("change", updateNDVIPage);
updateNDVIPage();
