const weatherLocation = document.getElementById("weatherLocation");
const weatherYear = document.getElementById("weatherYear");
const weatherMetric = document.getElementById("weatherMetric");

const weatherDescription =
    document.getElementById("weatherFilterDescription");

const weatherMessage =
    document.getElementById("weatherChartMessage");

const weatherCanvas =
    document.getElementById("weatherTrendChart");

let weatherChart = null;

const weatherUnits = {
    temperature: "°C",
    rainfall: "mm",
    humidity: "%",
    wind: "km/h"
};

const weatherLabels = {
    temperature: "Temperature",
    rainfall: "Rainfall",
    humidity: "Relative Humidity",
    wind: "Wind Speed"
};

function updateWeatherFilters() {
    const location = weatherLocation.value;
    const year = weatherYear.value;
    const metric = weatherMetric.value;

    const period = year === "all" ? "All Years" : year;

    weatherDescription.textContent =
        `Selected location: ${location} | Period: ${period} | Variable: ${weatherLabels[metric]}`;

    weatherMessage.textContent =
        `No cleaned historical ${weatherLabels[metric].toLowerCase()} data is connected for ${location} (${period}) yet.`;

    // Do not display invented weather measurements.
    if (weatherChart) {
        weatherChart.data.labels = [];
        weatherChart.data.datasets[0].data = [];
        weatherChart.data.datasets[0].label =
            `${weatherLabels[metric]} (${weatherUnits[metric]})`;

        weatherChart.update();
    }
}

function initializeWeatherChart() {
    if (typeof Chart === "undefined") {
        weatherMessage.textContent =
            "Chart library is not available. Check your internet connection and Chart.js script.";
        return;
    }

    weatherChart = new Chart(weatherCanvas, {
        type: "line",

        data: {
            labels: [],
            datasets: [{
                label: "Temperature (°C)",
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
                    title: {
                        display: true,
                        text: "Weather Measurement"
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
}

weatherLocation.addEventListener("change", updateWeatherFilters);
weatherYear.addEventListener("change", updateWeatherFilters);
weatherMetric.addEventListener("change", updateWeatherFilters);

initializeWeatherChart();
updateWeatherFilters();