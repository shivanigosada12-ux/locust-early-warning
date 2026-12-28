
from flask import Flask, render_template, jsonify, request, session

import pandas as pd
import os

from services.open_meteo_service import get_weather_forecast

from services.future_prediction_service import (
    prepare_forecast_data,
    calculate_environmental_risk
)

from services.prediction_services import predict_locust_risk

from services.future_ml_prediction_service import (
    predict_future_locust_risk
)

from ndvi_map import generate_ndvi_map


app = Flask(__name__)

# Secret key required for Flask sessions
app.secret_key = "locustguard-development-secret-key"


# ==========================================
# DATASET PATHS
# ==========================================

DATA_DIR = os.path.join(
    app.root_path,
    "data",
    "processed"
)


# ==========================================
# LOAD HISTORICAL WEATHER DATASETS
# ==========================================

gujarat_weather = pd.read_csv(
    os.path.join(
        DATA_DIR,
        "Gujarat_Weather_ML_Ready.csv"
    )
)

rajasthan_weather = pd.read_csv(
    os.path.join(
        DATA_DIR,
        "Rajasthan_Weather_ML_Ready.csv"
    )
)

for df in [gujarat_weather, rajasthan_weather]:

    df["year"] = pd.to_numeric(
        df["year"],
        errors="coerce"
    )

    df["month"] = pd.to_numeric(
        df["month"],
        errors="coerce"
    )


# ==========================================
# LOAD NDVI DATASET
# ==========================================

NDVI_FILE = os.path.join(
    DATA_DIR,
    "ndvi",
    "ndvi_2019_2023.csv"
)

ndvi_data = pd.read_csv(NDVI_FILE)

ndvi_data.columns = (
    ndvi_data.columns.str.strip().str.lower()
)

ndvi_data["year"] = pd.to_numeric(
    ndvi_data["year"],
    errors="coerce"
)

ndvi_data["month"] = pd.to_numeric(
    ndvi_data["month"],
    errors="coerce"
)

ndvi_data["ndvi"] = pd.to_numeric(
    ndvi_data["ndvi"],
    errors="coerce"
)

ndvi_data["state"] = (
    ndvi_data["state"].astype(str).str.strip()
)


print("==========================================")
print("LocustGuard datasets loaded successfully")
print("==========================================")

print("NDVI data loaded:", ndvi_data.shape)

print(
    "Gujarat weather data loaded:",
    gujarat_weather.shape
)

print(
    "Rajasthan weather data loaded:",
    rajasthan_weather.shape
)


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# HISTORICAL WEATHER DATA API
# ==========================================

@app.route("/historical-weather")
def historical_weather():

    location = request.args.get(
        "location",
        "Gujarat"
    )

    year = request.args.get(
        "year",
        "all"
    )

    metric = request.args.get(
        "metric",
        "temperature"
    )

    datasets = {
        "Gujarat": gujarat_weather,
        "Rajasthan": rajasthan_weather
    }

    columns = {
        "temperature": "temp_mean",
        "rainfall": "precipitation",
        "humidity": "humidity",
        "wind": "wind_speed_max"
    }

    if location not in datasets or metric not in columns:

        return jsonify({
            "error": "Invalid selection"
        }), 400

    df = datasets[location].copy()

    if year != "all":

        try:

            df = df[
                df["year"] == int(year)
            ]

        except ValueError:

            return jsonify({
                "error": "Invalid year"
            }), 400

    result = {

        "labels": [
            f"{int(row.year)}-{int(row.month):02d}"
            for row in df.itertuples()
        ],

        "values": df[columns[metric]].tolist(),

        "summary": {

            "temperature": round(
                df["temp_mean"].mean(),
                1
            ) if not df.empty else None,

            "rainfall": round(
                df["precipitation"].mean(),
                1
            ) if not df.empty else None,

            "humidity": round(
                df["humidity"].mean(),
                1
            ) if not df.empty else None,

            "wind": round(
                df["wind_speed_max"].mean(),
                1
            ) if not df.empty else None
        }
    }

    return jsonify(result)


# ==========================================
# NDVI DATA API
# ==========================================

@app.route("/ndvi-data")
def get_ndvi_data():

    location = request.args.get(
        "location",
        "Gujarat"
    )

    year = request.args.get(
        "year",
        "all"
    )

    if location not in ["Gujarat", "Rajasthan"]:

        return jsonify({
            "error": "Invalid location"
        }), 400

    df = ndvi_data[
        ndvi_data["state"].str.lower()
        == location.lower()
    ].copy()

    if year != "all":

        try:

            df = df[
                df["year"] == int(year)
            ]

        except ValueError:

            return jsonify({
                "error": "Invalid year"
            }), 400

    monthly_ndvi = (
        df.groupby("month")["ndvi"]
        .mean()
        .reindex(range(1, 13))
    )

    values = [

        None if pd.isna(value)
        else round(float(value), 4)

        for value in monthly_ndvi
    ]

    return jsonify({

        "labels": list(range(1, 13)),

        "values": values

    })


# ==========================================
# DASHBOARD PAGE WITH WEATHER AND ML
# ==========================================

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    result = None
    error = None

    location = request.values.get(
        "region",
        request.values.get(
            "location",
            "Gujarat"
        )
    )

    year = request.values.get(
        "year",
        "2020"
    )

    month = request.values.get(
        "month",
        "7"
    )

    if location not in ["Gujarat", "Rajasthan"]:

        location = "Gujarat"

    temperature = "--"
    humidity = "--"
    rainfall = "--"
    wind_speed = "--"
    ndvi = "--"

    selected_year = 2020
    selected_month = 7

    weather_df = (
        gujarat_weather
        if location == "Gujarat"
        else rajasthan_weather
    )

    # ======================================
    # WEATHER AND NDVI VALUES
    # ======================================

    try:

        selected_year = int(year)
        selected_month = int(month)

        if not 1 <= selected_month <= 12:

            raise ValueError(
                "Month must be between 1 and 12."
            )

        weather_row = weather_df[
            (weather_df["year"] == selected_year) &
            (weather_df["month"] == selected_month)
        ]

        if not weather_row.empty:

            weather_row = weather_row.iloc[0]

            temperature = (

                round(
                    float(weather_row["temp_mean"]),
                    1
                )

                if pd.notna(weather_row["temp_mean"])
                else "--"
            )

            humidity = (

                round(
                    float(weather_row["humidity"]),
                    1
                )

                if pd.notna(weather_row["humidity"])
                else "--"
            )

            rainfall = (

                round(
                    float(weather_row["precipitation"]),
                    1
                )

                if pd.notna(weather_row["precipitation"])
                else "--"
            )

            wind_speed = (

                round(
                    float(weather_row["wind_speed_max"]),
                    1
                )

                if pd.notna(weather_row["wind_speed_max"])
                else "--"
            )

        ndvi_row = ndvi_data[

            (ndvi_data["state"].str.lower()
             == location.lower()) &

            (ndvi_data["year"] == selected_year) &

            (ndvi_data["month"] == selected_month)

        ]

        if (
            not ndvi_row.empty
            and ndvi_row["ndvi"].notna().any()
        ):

            ndvi = round(
                float(ndvi_row["ndvi"].mean()),
                4
            )

    except (ValueError, TypeError) as e:

        error = str(e)

    # ======================================
    # RUN HISTORICAL ML PREDICTION
    # ======================================

    if request.method == "POST" and error is None:

        try:

            ppt = float(
                request.form["ppt"]
            )

            tmax = float(
                request.form["tmax"]
            )

            soilmoisture = float(
                request.form["soilmoisture"]
            )

            print(
                "\n========== ML PREDICTION STARTED =========="
            )

            print("Region:", location)
            print("Year:", selected_year)
            print("Month:", selected_month)
            print("PPT:", ppt)
            print("TMAX:", tmax)
            print("Soil Moisture:", soilmoisture)

            result = predict_locust_risk(

                region=location,

                year=selected_year,

                month=selected_month,

                ppt=ppt,

                tmax=tmax,

                soilmoisture=soilmoisture

            )

            session["latest_prediction"] = result

            print(
                "ML PREDICTION RESULT:",
                result
            )

            print("Prediction saved in session.")

            print(
                "========== ML PREDICTION COMPLETED ==========\n"
            )

        except (ValueError, KeyError) as e:

            error = (
                f"Invalid prediction input: {str(e)}"
            )

            print(
                "ML PREDICTION ERROR:",
                error
            )

        except Exception as e:

            error = str(e)

            print(
                "ML PREDICTION ERROR:",
                error
            )

    # ======================================
    # RISK CLASSIFICATION
    # ======================================

    risk_level = "Not Available"
    risk_probability = None
    prediction_date = "Not Available"

    if result is not None:

        risk_level = result.get(
            "risk_level",
            "Not Available"
        )

        risk_probability = result.get(
            "probability"
        )

        prediction_date = (

            f"{result.get('target_year')}-"

            f"{int(result.get('target_month')):02d}"

        )

    # ======================================
    # SEND DATA TO DASHBOARD
    # ======================================

    return render_template(

        "dashboard.html",

        location=location,

        temperature=temperature,

        humidity=humidity,

        rainfall=rainfall,

        wind_speed=wind_speed,

        ndvi=ndvi,

        risk_level=risk_level,

        risk_probability=risk_probability,

        prediction_date=prediction_date,

        result=result,

        error=error,

        selected_year=selected_year,

        selected_month=selected_month

    )


# ==========================================
# ALERTS PAGE
# ==========================================

@app.route("/alerts")
def alerts():

    latest_prediction = session.get(
        "latest_prediction"
    )

    print("==========================================")
    print("ALERTS PAGE OPENED")
    print("SAVED PREDICTION:", latest_prediction)
    print("==========================================")

    return render_template(

        "alerts.html",

        prediction=latest_prediction

    )


# ==========================================
# MAP PAGE
# ==========================================

@app.route("/map")
def map_page():

    location = request.args.get(
        "location",
        "Gujarat"
    )

    year = request.args.get(
        "year",
        "2023"
    )

    if location not in ["Gujarat", "Rajasthan"]:

        location = "Gujarat"

    if year not in [
        "2019",
        "2020",
        "2021",
        "2022",
        "2023",
        "all"
    ]:

        year = "2023"

    generate_ndvi_map(

        location=location,

        year=year

    )

    return render_template(

        "map.html",

        selected_location=location,

        selected_year=year

    )


# ==========================================
# NDVI PAGE
# ==========================================

@app.route("/ndvi")
def ndvi_page():

    return render_template("ndvi.html")


# ==========================================
# LOCUST ML PREDICTION PAGE
# ==========================================

@app.route("/predict", methods=["GET", "POST"])
def predict():

    result = None
    error = None

    if request.method == "POST":

        try:

            region = request.form["region"]

            year = int(
                request.form["year"]
            )

            month = int(
                request.form["month"]
            )

            ppt = float(
                request.form["ppt"]
            )

            tmax = float(
                request.form["tmax"]
            )

            soilmoisture = float(
                request.form["soilmoisture"]
            )

            if region not in ["Gujarat", "Rajasthan"]:

                raise ValueError(
                    "Select a valid region."
                )

            if not 1 <= month <= 12:

                raise ValueError(
                    "Month must be between 1 and 12."
                )

            result = predict_locust_risk(

                region=region,

                year=year,

                month=month,

                ppt=ppt,

                tmax=tmax,

                soilmoisture=soilmoisture

            )

            session["latest_prediction"] = result

        except Exception as e:

            error = str(e)

    return render_template(

        "predict.html",

        result=result,

        error=error

    )


# ==========================================
# SHORT-TERM WEATHER FORECAST API
# ==========================================

@app.route("/weather-forecast/<region>")
def weather_forecast(region):

    try:

        data = get_weather_forecast(region)

        return jsonify({

            "status": "success",

            "region": data["region"],

            "city": data["city"],

            "current_weather": data["current"],

            "16_day_forecast": data["daily"]

        })

    except ValueError as e:

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 400

    except Exception as e:

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# ==========================================
# WEATHER FORECAST FOR A SELECTED DATE
# ==========================================

@app.route(
    "/weather-forecast/<region>/<forecast_date>"
)
def selected_date_forecast(region, forecast_date):

    try:

        from datetime import date

        selected_date = date.fromisoformat(
            forecast_date
        )

        data = get_weather_forecast(region)

        daily = data["daily"]

        dates = daily.get("time", [])

        if forecast_date not in dates:

            return jsonify({

                "status": "error",

                "message": (
                    "Selected date is outside "
                    "the available 16-day forecast."
                )

            }), 400

        index = dates.index(forecast_date)

        hourly = data["hourly"]

        humidity_values = [

            value

            for time, value in zip(

                hourly["time"],

                hourly["relative_humidity_2m"]

            )

            if time.startswith(forecast_date)

            and value is not None

        ]

        humidity = (

            round(
                sum(humidity_values) /
                len(humidity_values),
                1
            )

            if humidity_values

            else None

        )

        return jsonify({

            "status": "success",

            "region": region,

            "city": data["city"],

            "date": forecast_date,

            "temperature_max": (
                daily["temperature_2m_max"][index]
            ),

            "temperature_min": (
                daily["temperature_2m_min"][index]
            ),

            "humidity": humidity,

            "rainfall": (
                daily["precipitation_sum"][index]
            ),

            "rain_probability": (
                daily["precipitation_probability_max"][index]
            ),

            "wind_speed": (
                daily["wind_speed_10m_max"][index]
            )

        })

    except ValueError as e:

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 400

    except Exception as e:

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# ==========================================
# 3-DAY ROLLING FUTURE ML + ENVIRONMENTAL RISK API
# ==========================================

@app.route("/future-risk/<region>")
def future_risk(region):

    try:

        # Validate region
        if region not in ["Gujarat", "Rajasthan"]:

            return jsonify({

                "status": "error",

                "message": "Invalid region selected."

            }), 400

        # 1. Get latest Open-Meteo forecast
        weather_data = get_weather_forecast(
            region
        )

        # 2. Prepare exactly 3 forecast days
        forecast_df = prepare_forecast_data(
            weather_data
        )

        # 3. Calculate environmental risk
        risk_df = calculate_environmental_risk(
            forecast_df.copy()
        )

        # 4. Run Random Forest future prediction
        ml_predictions = predict_future_locust_risk(
            region,
            forecast_df
        )

        # 5. Convert dates into strings
        risk_df["date"] = (
            risk_df["date"].dt.strftime("%Y-%m-%d")
        )

        # 6. Combine ML and environmental results
        records = []

        for index, prediction in enumerate(ml_predictions):

            row = risk_df.iloc[index]

            records.append({

                "date": row["date"],

                "temp_max": float(row["temp_max"]),

                "temp_min": float(row["temp_min"]),

                "temp_mean": float(row["temp_mean"]),

                "precipitation": float(row["precipitation"]),

                "humidity": float(row["humidity"]),

                "wind_speed_max": float(row["wind_speed_max"]),

                "soil_moisture": float(row["soil_moisture"]),

                # Environmental risk
                "environmental_risk_score": int(
                    row["risk_score"]
                ),

                "environmental_risk_level": row["risk_level"],

                # Random Forest ML prediction
                "locust_probability": prediction[
                    "locust_probability"
                ],

                "locust_prediction": prediction[
                    "prediction"
                ],

                "locust_status": prediction[
                    "locust_status"
                ],

                "ml_risk_level": prediction[
                    "risk_level"
                ]

            })

        # 7. Calculate ML summary
        ml_summary = {

            "predicted_presence": sum(
                item["locust_prediction"] == 1
                for item in records
            ),

            "predicted_absence": sum(
                item["locust_prediction"] == 0
                for item in records
            )

        }

        # 8. Calculate environmental summary
        environmental_summary = {

            "high": int(
                (risk_df["risk_level"] == "High").sum()
            ),

            "moderate": int(
                (risk_df["risk_level"] == "Moderate").sum()
            ),

            "low": int(
                (risk_df["risk_level"] == "Low").sum()
            )

        }

        return jsonify({

            "status": "success",

            "region": region,

            "city": weather_data["city"],

            "forecast_type": (
                "Rolling 3-Day Future Locust ML Prediction"
            ),

            "forecast_days": len(records),

            "ml_summary": ml_summary,

            "environmental_summary": environmental_summary,

            "forecast": records

        })

    except Exception as e:

        print(
            "FUTURE ML PREDICTION ERROR:",
            str(e)
        )

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500

# ==========================================
# HISTORICAL LOCUST RISK API
# ==========================================

@app.route("/historical-risk/<region>/<int:year>/<int:month>")
def historical_risk(region, year, month):

    try:
        if region not in ["Gujarat", "Rajasthan"]:
            return jsonify({
                "status": "error",
                "message": "Invalid region"
            }), 400

        if not 1 <= month <= 12:
            return jsonify({
                "status": "error",
                "message": "Month must be between 1 and 12"
            }), 400

        df = (
            gujarat_weather
            if region == "Gujarat"
            else rajasthan_weather
        )

        row = df[
            (df["year"] == year) &
            (df["month"] == month)
        ]

        if row.empty:
            return jsonify({
                "status": "error",
                "message": "No historical weather data for this period"
            }), 404

        row = row.iloc[0]

        prediction = predict_locust_risk(
            region=region,
            year=year,
            month=month,
            ppt=float(row["precipitation"]),
            tmax=float(row["temp_max"]),
            soilmoisture=float(row["soil_moisture"])
        )

        return jsonify({
            "status": "success",
            "mode": "historical",
            "region": region,
            "date": f"{year}-{month:02d}",
            "temperature": float(row["temp_mean"]),
            "rainfall": float(row["precipitation"]),
            "humidity": float(row["humidity"]),
            "wind": float(row["wind_speed_max"]),
            "risk_level": prediction.get("risk_level"),
            "locust_probability": prediction.get("probability"),
            "locust_prediction": prediction.get("prediction"),
            "risk_score": None
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
    
# ==========================================
# START FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(debug=True)
