const locationFilter = document.getElementById("location");
const yearFilter = document.getElementById("year");
const filterDescription = document.getElementById("filterDescription");
const chartMessage = document.getElementById("chartMessage");

const chartCanvas = document.getElementById("ndviChart");

const ndviChart = new Chart(chartCanvas, {
    type: "line",

    data: {
        labels: [],
        datasets: [{
            label: "Average NDVI",
            data: [],
            borderWidth: 2,
            tension: 0.3,
            fill: false
        }]
    },

    options: {
        responsive: true,
        maintainAspectRatio: false,

        scales: {
            y: {
                min: -1,
                max: 1,
                title: {
                    display: true,
                    text: "NDVI Value"
                }
            },

            x: {
                title: {
                    display: true,
                    text: "Date"
                }
            }
        },

        plugins: {
            legend: {
                display: true
            }
        }
    }
});

// Update the selected filters.
// Actual NDVI data will be connected after cleaning.
function updateNDVIPage() {
    const location = locationFilter.value;
    const year = yearFilter.value;

    const yearText = year === "all" ? "all available years" : year;

    filterDescription.textContent =
        `Selected monitoring area: ${location}, ${yearText}.`;

    chartMessage.textContent =
        `No cleaned NDVI records are connected for ${location} (${yearText}) yet.`;

    chartMessage.style.display = "flex";

    // Keep the chart empty until real data is connected.
    ndviChart.data.labels = [];
    ndviChart.data.datasets[0].data = [];
    ndviChart.update();
}

locationFilter.addEventListener("change", updateNDVIPage);
yearFilter.addEventListener("change", updateNDVIPage);

// Set the initial page state.
updateNDVIPage();