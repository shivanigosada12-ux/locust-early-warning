// =======================================
// LOCUSTGUARD INTERACTIVE MAP
// State-level demonstration markers
// =======================================

document.addEventListener("DOMContentLoaded", function () {

    const mapElement = document.getElementById("map");

    if (!mapElement) return;

    if (typeof L === "undefined") {
        console.error("Leaflet library not loaded.");
        return;
    }

    // Initialize map
    const map = L.map("map").setView([24.0, 73.0], 6);

    // OpenStreetMap tiles
    L.tileLayer(
        "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
        {
            maxZoom: 18,
            attribution: "&copy; OpenStreetMap contributors"
        }
    ).addTo(map);

    // Approximate state-level reference positions.
    // These are NOT actual monitoring stations.

    const locations = {

        gujarat: {
            name: "Gujarat",
            coordinates: [22.3, 71.5],
            description:
                "Approximate reference position for Gujarat. " +
                "Actual monitoring locations will be added later."
        },

        rajasthan: {
            name: "Rajasthan",
            coordinates: [26.8, 73.8],
            description:
                "Approximate reference position for Rajasthan. " +
                "Actual monitoring locations will be added later."
        }

    };

    // Create markers
    const markers = {};

    Object.keys(locations).forEach(function (key) {

        const location = locations[key];

        markers[key] = L.marker(location.coordinates)
            .addTo(map)
            .bindPopup(
                "<b>" + location.name + "</b><br>" +
                "State-level demo reference marker"
            );

    });

    const stateSelect =
        document.getElementById("stateSelect");

    const mapDescription =
        document.getElementById("mapDescription");

    // Show selected state
    function updateMap(selection) {

        Object.keys(markers).forEach(function (key) {
            map.removeLayer(markers[key]);
        });

        if (selection === "all") {

            markers.gujarat.addTo(map);
            markers.rajasthan.addTo(map);

            map.fitBounds(
                L.latLngBounds(
                    locations.gujarat.coordinates,
                    locations.rajasthan.coordinates
                ),
                { padding: [40, 40] }
            );

            mapDescription.textContent =
                "Showing both Gujarat and Rajasthan.";

        } else {

            const location = locations[selection];

            markers[selection].addTo(map);

            map.setView(location.coordinates, 7);

            mapDescription.textContent =
                location.description;

        }

    }

    // Listen for selection changes
    stateSelect.addEventListener("change", function () {

        updateMap(this.value);

    });

    // Initial map
    updateMap("all");

    console.log("LocustGuard map loaded successfully.");

});