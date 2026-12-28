const locationFilter = document.getElementById("location");
const yearFilter = document.getElementById("year");
const filterDescription = document.getElementById("filterDescription");
const chartMessage = document.getElementById("chartMessage");
const chartCanvas = document.getElementById("ndviChart");
const ndviMapFrame = document.getElementById("ndviMapFrame");

const ndviChart = new Chart(chartCanvas, {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "Average NDVI",
            data: [],
            borderColor: "#4ade80",
            backgroundColor: "rgba(74, 222, 128, 0.16)",
            borderWidth: 2.5,
            tension: 0.35,
            fill: true,
            spanGaps: false,
            pointRadius: 4,
        }],
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            y: {
                min: 0,
                max: 0.9,
                title: { display: true, text: "NDVI Value", color: "#98b5a4" },
                ticks: { color: "#98b5a4" },
                grid: { color: "rgba(134, 239, 172, 0.12)" },
            },
            x: {
                title: { display: true, text: "Month", color: "#98b5a4" },
                ticks: { color: "#98b5a4" },
                grid: { color: "rgba(134, 239, 172, 0.1)" },
            },
        },
        plugins: {
            legend: { labels: { color: "#d7eee0" } },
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
