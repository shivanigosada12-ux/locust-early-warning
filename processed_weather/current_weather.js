const locations = {
    Gujarat: {
        latitude: 23.16,
        longitude: 72.66
    },
    Rajasthan: {
        latitude: 27.10,
        longitude: 75.78
    }
};

async function getCurrentWeather(state, location) {
    const url = `https://api.open-meteo.com/v1/forecast?latitude=${location.latitude}&longitude=${location.longitude}&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m&timezone=Asia%2FKolkata`;

    try {
        const response = await fetch(url);

        if (!response.ok) {
            throw new Error("Weather API request failed");
        }

        const data = await response.json();

        console.log(state, "Current Weather:");
        console.log(data.current);

        return data.current;

    } catch (error) {
        console.error(state, "Weather Error:", error);
    }
}

async function loadCurrentWeather() {
    for (const [state, location] of Object.entries(locations)) {
        await getCurrentWeather(state, location);
    }
}

loadCurrentWeather();