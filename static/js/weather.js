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
    weatherMessage.style.display = "flex";

    try {
        const response = await fetch(
            `/historical-weather?location=${encodeURIComponent(location)}&year=${encodeURIComponent(year)}&metric=${encodeURIComponent(metric)}`
        );

        if (!response.ok) {
            throw new Error("Unable to load historical data");
        }

        const data = await response.json();

        const fmt = (value, unit) =>
            value !== null && value !== undefined ? `${value} ${unit}` : "--";

        // UPDATE HISTORICAL WEATHER SUMMARY CARDS
        document.getElementById("weatherTemperature").textContent =
            fmt(data.summary.temperature, "°C");

        document.getElementById("weatherRainfall").textContent =
            fmt(data.summary.rainfall, "mm");

        document.getElementById("weatherHumidity").textContent =
            fmt(data.summary.humidity, "%");

        document.getElementById("weatherWind").textContent =
            fmt(data.summary.wind, "km/h");

        weatherChart.data.labels = data.labels;
        weatherChart.data.datasets[0].data = data.values;
        weatherChart.data.datasets[0].label =
            `${weatherLabels[metric]} (${weatherUnits[metric]})`;

        weatherChart.update();

        weatherMessage.style.display = "none";

    } catch (error) {
        weatherMessage.textContent =
            "Unable to load historical weather data.";
        weatherMessage.style.display = "flex";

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
    const state = locationSelect.value;

    document.getElementById("currentWeatherLocation").textContent = state;
    document.getElementById("currentWeatherStatus").textContent = "Loading...";

    try {
        const response = await fetch(
            `/weather-forecast/${encodeURIComponent(state)}`
        );
        if (!response.ok) throw new Error("API request failed");

        const data = await response.json();
        const current = data.current_weather;

        document.getElementById("currentTemperature").textContent =
            (current.temperature_2m ?? "--") + " °C";

        document.getElementById("currentHumidity").textContent =
            (current.relative_humidity_2m ?? "--") + " %";

        document.getElementById("currentRainfall").textContent =
            (current.precipitation ?? "--") + " mm";

        document.getElementById("currentWind").textContent =
            (current.wind_speed_10m ?? "--") + " km/h";

        document.getElementById("currentWeatherTime").textContent =
            "Updated: " + (current.time ?? "--");

        document.getElementById("currentWeatherStatus").textContent =
            `Weather data connected (${data.city})`;

    } catch (error) {
        document.getElementById("currentWeatherStatus").textContent =
            "Unable to load weather data. Please try again.";
        console.error(error);
    }
}

document.getElementById("locationSelect")
    .addEventListener("change", loadCurrentWeather);

loadCurrentWeather();