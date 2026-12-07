// ========================================
// LOCUSTGUARD DASHBOARD
// Interactive Environmental Charts
// DEMO DATA ONLY
// ========================================

document.addEventListener("DOMContentLoaded", function () {

    console.log("LocustGuard Dashboard Loaded");


    // ------------------------------------
    // 1. DEMO ENVIRONMENTAL DATA
    // ------------------------------------

    const demoData = {

        Gujarat: {

            labels: [
                "Day 1",
                "Day 2",
                "Day 3",
                "Day 4",
                "Day 5",
                "Day 6",
                "Day 7"
            ],

            temperature: [29, 31, 32, 30, 33, 34, 31],

            rainfall: [2, 0, 5, 3, 0, 1, 4],

            humidity: [65, 70, 68, 72, 75, 69, 67]

        },


        Rajasthan: {

            labels: [
                "Day 1",
                "Day 2",
                "Day 3",
                "Day 4",
                "Day 5",
                "Day 6",
                "Day 7"
            ],

            temperature: [32, 34, 35, 33, 36, 37, 34],

            rainfall: [0, 1, 0, 2, 0, 0, 1],

            humidity: [45, 48, 46, 50, 52, 47, 49]

        }

    };


    // ------------------------------------
    // 2. CHECK CHART.JS
    // ------------------------------------

    if (typeof Chart === "undefined") {

        console.error("Chart.js library is not loaded.");

        return;

    }


    // ------------------------------------
    // 3. GET HTML ELEMENTS
    // ------------------------------------

    const locationSelect =
        document.getElementById("locationSelect");

    const temperatureCanvas =
        document.getElementById("temperatureChart");

    const rainfallCanvas =
        document.getElementById("rainfallChart");

    const humidityCanvas =
        document.getElementById("humidityChart");


    if (
        !locationSelect ||
        !temperatureCanvas ||
        !rainfallCanvas ||
        !humidityCanvas
    ) {

        console.error("Dashboard chart elements are missing.");

        return;

    }


    // ------------------------------------
    // 4. CREATE TEMPERATURE CHART
    // ------------------------------------

    const temperatureChart = new Chart(
        temperatureCanvas,
        {

            type: "line",

            data: {

                labels: [],

                datasets: [{

                    label: "Temperature (°C)",

                    data: [],

                    borderColor: "#e67e22",

                    backgroundColor: "rgba(230,126,34,0.15)",

                    borderWidth: 3,

                    tension: 0.4,

                    fill: true

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {
                        display: true
                    }

                },

                scales: {

                    y: {
                        title: {
                            display: true,
                            text: "Temperature (°C)"
                        }
                    }

                }

            }

        }
    );


    // ------------------------------------
    // 5. CREATE RAINFALL CHART
    // ------------------------------------

    const rainfallChart = new Chart(
        rainfallCanvas,
        {

            type: "bar",

            data: {

                labels: [],

                datasets: [{

                    label: "Rainfall (mm)",

                    data: [],

                    backgroundColor: "#3498db",

                    borderRadius: 5

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {
                        display: true
                    }

                },

                scales: {

                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: "Rainfall (mm)"
                        }
                    }

                }

            }

        }
    );


    // ------------------------------------
    // 6. CREATE HUMIDITY CHART
    // ------------------------------------

    const humidityChart = new Chart(
        humidityCanvas,
        {

            type: "line",

            data: {

                labels: [],

                datasets: [{

                    label: "Humidity (%)",

                    data: [],

                    borderColor: "#3498db",

                    backgroundColor: "rgba(52,152,219,0.15)",

                    borderWidth: 3,

                    tension: 0.4,

                    fill: true

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {
                        display: true
                    }

                },

                scales: {

                    y: {
                        min: 0,
                        max: 100,
                        title: {
                            display: true,
                            text: "Humidity (%)"
                        }
                    }

                }

            }

        }
    );


    // ------------------------------------
    // 7. UPDATE CHARTS BASED ON LOCATION
    // ------------------------------------

    function updateDashboard(location) {

        const data = demoData[location];

        if (!data) return;


        // Update temperature

        temperatureChart.data.labels = data.labels;

        temperatureChart.data.datasets[0].data =
            data.temperature;

        temperatureChart.update();


        // Update rainfall

        rainfallChart.data.labels = data.labels;

        rainfallChart.data.datasets[0].data =
            data.rainfall;

        rainfallChart.update();


        // Update humidity

        humidityChart.data.labels = data.labels;

        humidityChart.data.datasets[0].data =
            data.humidity;

        humidityChart.update();


        console.log(
            "Dashboard updated for:",
            location
        );

    }


    // ------------------------------------
    // 8. LOCATION SELECTION
    // ------------------------------------

    locationSelect.addEventListener(
        "change",
        function () {

            const selectedLocation = this.value;

            updateDashboard(selectedLocation);

        }
    );


    // ------------------------------------
    // 9. LOAD DEFAULT LOCATION
    // ------------------------------------

    updateDashboard(locationSelect.value);


    console.log(
        "All LocustGuard charts initialized successfully."
    );

});