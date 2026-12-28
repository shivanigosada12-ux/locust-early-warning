
from services.open_meteo_service import get_weather_forecast


# ==========================================
# TEST GUJARAT
# ==========================================

for region in ["Gujarat", "Rajasthan"]:

    print("\n================================")
    print("WEATHER REPORT:", region)
    print("================================")

    try:

        data = get_weather_forecast(region)

        print("City:", data["city"])

        print("\nCURRENT WEATHER:")

        for key, value in data["current"].items():
            print(key, ":", value)

        print("\n16-DAY FORECAST:")

        daily = data["daily"]

        for i in range(len(daily["time"])):

            print("\nDate:", daily["time"][i])

            print(
                "Maximum Temperature:",
                daily["temperature_2m_max"][i]
            )

            print(
                "Minimum Temperature:",
                daily["temperature_2m_min"][i]
            )

            print(
                "Rainfall:",
                daily["precipitation_sum"][i]
            )

            print(
                "Rain Probability:",
                daily["precipitation_probability_max"][i]
            )

            print(
                "Wind Speed:",
                daily["wind_speed_10m_max"][i]
            )

    except Exception as e:

        print("WEATHER API ERROR:", str(e))


print("\nOPEN-METEO TEST FINISHED!")
