const locationFilter = document.getElementById("location");
const yearFilter = document.getElementById("year");
const filterDescription = document.getElementById("filterDescription");
const chartMessage = document.getElementById("chartMessage");

const chartCanvas = document.getElementById("ndviChart");

// Initialize NDVI chart
const ndviChart = new Chart(chartCanvas, {
    type: "line",

    data: {
        labels: [],
        datasets: [{
            label: "Average NDVI",
            data: [],
            borderWidth: 2,
            tension: 0.3,
            fill: false,
            spanGaps: false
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
                    text: "Month"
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


// Load NDVI data from Flask
async function updateNDVIPage() {

    const location = locationFilter.value;
    const year = yearFilter.value;

    const yearText =
        year === "all" ? "all available years" : year;

    filterDescription.textContent =
        `Selected monitoring area: ${location}, ${yearText}.`;

    chartMessage.textContent = "Loading NDVI data...";
    chartMessage.style.display = "flex";

    try {

        const response = await fetch(
            `/ndvi-data?location=${location}&year=${year}`
        );

        if (!response.ok) {
            throw new Error("Unable to load NDVI data");
        }

        const data = await response.json();

        const monthNames = [
            "January", "February", "March", "April",
            "May", "June", "July", "August",
            "September", "October", "November", "December"
        ];

        // Update chart
        ndviChart.data.labels = monthNames;

        ndviChart.data.datasets[0].data = data.values;

        ndviChart.data.datasets[0].label =
            `Average NDVI - ${location} (${yearText})`;

        ndviChart.update();


        // Calculate summary values
        const validValues = data.values.filter(
            value => value !== null && value !== undefined
        );

        const average = validValues.length
            ? validValues.reduce((sum, value) => sum + value, 0)
                / validValues.length
            : null;

        const minimum = validValues.length
            ? Math.min(...validValues)
            : null;

        const maximum = validValues.length
            ? Math.max(...validValues)
            : null;


        // Update summary cards
        document.getElementById("averageNDVI").textContent =
            average !== null ? average.toFixed(4) : "--";

        document.getElementById("minimumNDVI").textContent =
            minimum !== null ? minimum.toFixed(4) : "--";

        document.getElementById("maximumNDVI").textContent =
            maximum !== null ? maximum.toFixed(4) : "--";

        document.getElementById("ndviRecords").textContent =
            validValues.length + " / 12";


        // Hide loading message
        chartMessage.style.display = "none";

    } catch (error) {

        chartMessage.textContent =
            "Unable to load NDVI data. Please try again.";

        chartMessage.style.display = "flex";

        console.error("NDVI Error:", error);
    }
}


// Location filter
locationFilter.addEventListener(
    "change",
    updateNDVIPage
);


// Year filter
yearFilter.addEventListener(
    "change",
    updateNDVIPage
);


// Load data when page opens
updateNDVIPage();