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

async function updateWeatherFilters() {
    const location = weatherLocation.value;
    const year = weatherYear.value;
    const metric = weatherMetric.value;

    const period = year === "all" ? "All Years" : year;

    weatherDescription.textContent =
        `Selected location: ${location} | Period: ${period} | Variable: ${weatherLabels[metric]}`;

    weatherMessage.textContent = "Loading historical weather data...";

    try {
        const response = await fetch(
            `/historical-weather?location=${location}&year=${year}&metric=${metric}`
        );

        if (!response.ok) {
            throw new Error("Unable to load historical data");
        }

        const data = await response.json();
        // UPDATE HISTORICAL WEATHER SUMMARY CARDS

document.getElementById("weatherTemperature").textContent =
    data.summary.temperature + " °C";

document.getElementById("weatherRainfall").textContent =
    data.summary.rainfall + " mm";

document.getElementById("weatherHumidity").textContent =
    data.summary.humidity + " %";

document.getElementById("weatherWind").textContent =
    data.summary.wind + " km/h";

        weatherChart.data.labels = data.labels;
        weatherChart.data.datasets[0].data = data.values;
        weatherChart.data.datasets[0].label =
            `${weatherLabels[metric]} (${weatherUnits[metric]})`;

        weatherChart.update();

        weatherMessage.textContent =
            `Showing ${data.values.length} monthly records for ${location}.`;

    } catch (error) {
        weatherMessage.textContent =
            "Unable to load historical weather data.";

        console.error(error);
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
// CURRENT WEATHER API

async function loadCurrentWeather() {
    const locationSelect = document.getElementById("locationSelect");

    const locations = {
        Gujarat: { latitude: 23.16, longitude: 72.66 },
        Rajasthan: { latitude: 27.10, longitude: 75.78 }
    };

    const state = locationSelect.value;
    const location = locations[state];

    document.getElementById("currentWeatherLocation").textContent = state;
    document.getElementById("currentWeatherStatus").textContent = "Loading...";

    const url = `https://api.open-meteo.com/v1/forecast?latitude=${location.latitude}&longitude=${location.longitude}&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m&timezone=Asia%2FKolkata`;

    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error("API request failed");

        const data = await response.json();
        const current = data.current;

        document.getElementById("currentTemperature").textContent =
            current.temperature_2m + " °C";

        document.getElementById("currentHumidity").textContent =
            current.relative_humidity_2m + " %";

        document.getElementById("currentRainfall").textContent =
            current.precipitation + " mm";

        document.getElementById("currentWind").textContent =
            current.wind_speed_10m + " km/h";

        document.getElementById("currentWeatherTime").textContent =
            "Updated: " + current.time;

        document.getElementById("currentWeatherStatus").textContent =
            "Weather data connected successfully";

    } catch (error) {
        document.getElementById("currentWeatherStatus").textContent =
            "Unable to load weather data. Please try again.";
        console.error(error);
    }
}

document.getElementById("locationSelect")
    .addEventListener("change", loadCurrentWeather);

loadCurrentWeather();