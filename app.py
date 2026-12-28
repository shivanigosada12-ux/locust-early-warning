"""
LocustGuard — Future-Ready Locust Outbreak Early Warning System.

Flask application providing:
- Future pest outbreak predictions for ANY year (1985-2035+) via dual leak-free ensembles
- Rolling 12-month future outbreak outlook using 1985-2020 regional climatology
- Live Open-Meteo current weather + 31-day lag + 16-day forecast (with offline fallback)
- Sentinel-2 NDVI trends and interactive district-level OpenStreetMap choropleth
- Transparent, live ML validation metrics from ml/models/model_metrics.json
"""

from datetime import date, datetime
import os

import pandas as pd
from flask import Flask, jsonify, render_template, request, session

from ndvi_map import generate_ndvi_map
from services.future_ml_prediction_service import predict_future_locust_risk
from services.future_prediction_service import (
    calculate_environmental_risk,
    prepare_forecast_data,
)
from services.open_meteo_service import get_weather_forecast
from services.prediction_services import (
    get_climatology_row,
    get_model_metrics,
    predict_future_outlook,
    predict_locust_risk,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "locustguard-development-secret-key")

DATA_DIR = os.path.join(app.root_path, "data", "processed")
VALID_REGIONS = ("Gujarat", "Rajasthan")

# Load historical weather datasets
gujarat_weather = pd.read_csv(os.path.join(DATA_DIR, "Gujarat_Weather_ML_Ready.csv"))
rajasthan_weather = pd.read_csv(os.path.join(DATA_DIR, "Rajasthan_Weather_ML_Ready.csv"))
for _df in (gujarat_weather, rajasthan_weather):
    _df["year"] = pd.to_numeric(_df["year"], errors="coerce")
    _df["month"] = pd.to_numeric(_df["month"], errors="coerce")

# Load NDVI dataset
ndvi_data = pd.read_csv(os.path.join(DATA_DIR, "ndvi", "ndvi_2019_2023.csv"))
ndvi_data.columns = ndvi_data.columns.str.strip().str.lower()
ndvi_data["year"] = pd.to_numeric(ndvi_data["year"], errors="coerce")
ndvi_data["month"] = pd.to_numeric(ndvi_data["month"], errors="coerce")
ndvi_data["ndvi"] = pd.to_numeric(ndvi_data["ndvi"], errors="coerce")
ndvi_data["state"] = ndvi_data["state"].astype(str).str.strip()


def _safe_float(val):
    return None if pd.isna(val) else float(val)


def _safe_mean(series):
    if series.empty or series.isna().all():
        return None
    return round(float(series.mean()), 1)


def _parse_optional_float(value):
    if value is None or str(value).strip() == "":
        return None
    return float(value)


def _default_future_period():
    now = datetime.now()
    if now.month == 12:
        return now.year + 1, 1
    return now.year, now.month + 1


# ==========================================
# PAGE ROUTES
# ==========================================

@app.route("/")
def home():
    metrics = get_model_metrics()
    outlook_gj = predict_future_outlook("Gujarat", months=6)
    outlook_rj = predict_future_outlook("Rajasthan", months=6)
    return render_template(
        "index.html",
        metrics=metrics,
        gujarat_next=outlook_gj[0] if outlook_gj else None,
        rajasthan_next=outlook_rj[0] if outlook_rj else None,
    )


@app.route("/dashboard")
def dashboard():
    location = request.args.get("location", "Gujarat")
    if location not in VALID_REGIONS:
        location = "Gujarat"

    outlook = predict_future_outlook(location, months=12)
    next_month = outlook[0] if outlook else None
    metrics = get_model_metrics()

    # Latest NDVI average for quick snapshot
    ndvi_sub = ndvi_data[ndvi_data["state"].str.lower() == location.lower()]
    avg_ndvi = (
        round(float(ndvi_sub["ndvi"].mean()), 3)
        if not ndvi_sub.empty and ndvi_sub["ndvi"].notna().any()
        else "--"
    )

    latest_prediction = session.get("latest_prediction")
    return render_template(
        "dashboard.html",
        location=location,
        outlook=outlook,
        next_month=next_month,
        avg_ndvi=avg_ndvi,
        metrics=metrics,
        latest_prediction=latest_prediction,
        now_year=datetime.now().year,
    )


@app.route("/predict", methods=["GET", "POST"])
def predict():
    default_year, default_month = _default_future_period()
    result = None
    error = None
    form_state = {
        "region": request.values.get("region", "Rajasthan"),
        "year": request.values.get("year", str(default_year)),
        "month": request.values.get("month", str(default_month)),
        "ppt": request.values.get("ppt", ""),
        "tmax": request.values.get("tmax", ""),
        "soilmoisture": request.values.get("soilmoisture", ""),
        "humidity": request.values.get("humidity", ""),
        "wind_speed": request.values.get("wind_speed", ""),
    }

    if request.method == "POST":
        try:
            region = form_state["region"]
            year = int(form_state["year"])
            month = int(form_state["month"])
            result = predict_locust_risk(
                region=region,
                year=year,
                month=month,
                ppt=_parse_optional_float(form_state["ppt"]),
                tmax=_parse_optional_float(form_state["tmax"]),
                soilmoisture=_parse_optional_float(form_state["soilmoisture"]),
                humidity=_parse_optional_float(form_state["humidity"]),
                wind_speed=_parse_optional_float(form_state["wind_speed"]),
            )
            session["latest_prediction"] = result
        except Exception as e:
            error = str(e)

    metrics = get_model_metrics()
    return render_template(
        "predict.html",
        result=result,
        error=error,
        form_state=form_state,
        metrics=metrics,
    )


@app.route("/alerts")
def alerts():
    latest_prediction = session.get("latest_prediction")
    gj_outlook = predict_future_outlook("Gujarat", months=12)
    rj_outlook = predict_future_outlook("Rajasthan", months=12)
    elevated = [
        {**item, "region": "Gujarat"}
        for item in gj_outlook
        if item["probability"] >= 30
    ] + [
        {**item, "region": "Rajasthan"}
        for item in rj_outlook
        if item["probability"] >= 30
    ]
    elevated.sort(key=lambda x: (-x["probability"], x["date"]))
    return render_template(
        "alerts.html",
        prediction=latest_prediction,
        elevated_windows=elevated[:8],
        gujarat_next=gj_outlook[0] if gj_outlook else None,
        rajasthan_next=rj_outlook[0] if rj_outlook else None,
    )


@app.route("/ndvi")
def ndvi_page():
    return render_template("ndvi.html")


@app.route("/map")
def map_page():
    location = request.args.get("location", "Gujarat")
    year = request.args.get("year", "2023")
    if location not in VALID_REGIONS:
        location = "Gujarat"
    if year not in ("2019", "2020", "2021", "2022", "2023", "all"):
        year = "2023"
    generate_ndvi_map(location=location, year=year)
    return render_template(
        "map.html",
        selected_location=location,
        selected_year=year,
    )


# ==========================================
# JSON API ROUTES
# ==========================================

@app.route("/model-metrics")
def model_metrics_api():
    return jsonify(get_model_metrics())


@app.route("/climatology/<region>/<int:month>")
def climatology_api(region, month):
    if region not in VALID_REGIONS or not 1 <= month <= 12:
        return jsonify({"status": "error", "message": "Invalid region or month"}), 400
    return jsonify({"status": "success", "region": region, "month": month, "data": get_climatology_row(region, month)})


@app.route("/future-outlook/<region>")
def future_outlook_api(region):
    if region not in VALID_REGIONS:
        return jsonify({"status": "error", "message": "Invalid region"}), 400
    try:
        months = int(request.args.get("months", 12))
        start_year = request.args.get("start_year")
        start_month = request.args.get("start_month")
        sy = int(start_year) if start_year else None
        sm = int(start_month) if start_month else None
        outlook = predict_future_outlook(region, start_year=sy, start_month=sm, months=months)
        return jsonify({
            "status": "success",
            "region": region,
            "months": len(outlook),
            "summary": {
                "high": sum(1 for x in outlook if x["risk_level"] == "High Risk"),
                "moderate": sum(1 for x in outlook if x["risk_level"] == "Moderate Risk"),
                "low": sum(1 for x in outlook if x["risk_level"] == "Low Risk"),
                "peak_month": max(outlook, key=lambda x: x["probability"])["label"] if outlook else None,
                "peak_probability": max((x["probability"] for x in outlook), default=0),
            },
            "outlook": outlook,
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@app.route("/api/predict", methods=["POST"])
def api_predict():
    try:
        payload = request.get_json(silent=True) or request.form
        result = predict_locust_risk(
            region=payload["region"],
            year=int(payload["year"]),
            month=int(payload["month"]),
            ppt=_parse_optional_float(payload.get("ppt")),
            tmax=_parse_optional_float(payload.get("tmax")),
            soilmoisture=_parse_optional_float(payload.get("soilmoisture")),
            humidity=_parse_optional_float(payload.get("humidity")),
            wind_speed=_parse_optional_float(payload.get("wind_speed")),
        )
        session["latest_prediction"] = result
        return jsonify({"status": "success", "result": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@app.route("/historical-weather")
def historical_weather():
    location = request.args.get("location", "Gujarat")
    year = request.args.get("year", "all")
    metric = request.args.get("metric", "temperature")

    datasets = {"Gujarat": gujarat_weather, "Rajasthan": rajasthan_weather}
    columns = {
        "temperature": "temp_mean",
        "rainfall": "precipitation",
        "humidity": "humidity",
        "wind": "wind_speed_max",
    }

    if location not in datasets or metric not in columns:
        return jsonify({"error": "Invalid selection"}), 400

    df = datasets[location].copy()
    if year != "all":
        try:
            df = df[df["year"] == int(year)]
        except ValueError:
            return jsonify({"error": "Invalid year"}), 400

    return jsonify({
        "labels": [f"{int(r.year)}-{int(r.month):02d}" for r in df.itertuples()],
        "values": [_safe_float(v) for v in df[columns[metric]]],
        "summary": {
            "temperature": _safe_mean(df["temp_mean"]),
            "rainfall": _safe_mean(df["precipitation"]),
            "humidity": _safe_mean(df["humidity"]),
            "wind": _safe_mean(df["wind_speed_max"]),
        },
    })


@app.route("/ndvi-data")
def get_ndvi_data():
    location = request.args.get("location", "Gujarat")
    year = request.args.get("year", "all")
    if location not in VALID_REGIONS:
        return jsonify({"error": "Invalid location"}), 400

    df = ndvi_data[ndvi_data["state"].str.lower() == location.lower()].copy()
    if year != "all":
        try:
            df = df[df["year"] == int(year)]
        except ValueError:
            return jsonify({"error": "Invalid year"}), 400

    monthly_ndvi = df.groupby("month")["ndvi"].mean().reindex(range(1, 13))
    values = [None if pd.isna(v) else round(float(v), 4) for v in monthly_ndvi]
    return jsonify({"labels": list(range(1, 13)), "values": values})


@app.route("/weather-forecast/<region>")
def weather_forecast(region):
    try:
        data = get_weather_forecast(region)
        return jsonify({
            "status": "success",
            "region": data["region"],
            "city": data["city"],
            "current_weather": data["current"],
            "16_day_forecast": data["daily"],
        })
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 502


@app.route("/weather-forecast/<region>/<forecast_date>")
def selected_date_forecast(region, forecast_date):
    try:
        date.fromisoformat(forecast_date)
        data = get_weather_forecast(region)
        daily = data["daily"]
        dates = daily.get("time", [])
        if forecast_date not in dates:
            return jsonify({
                "status": "error",
                "message": "Selected date is outside the available 16-day forecast.",
            }), 400

        idx = dates.index(forecast_date)
        hourly = data["hourly"]
        hum_vals = [
            v for t, v in zip(hourly["time"], hourly["relative_humidity_2m"])
            if t.startswith(forecast_date) and v is not None
        ]
        humidity = round(sum(hum_vals) / len(hum_vals), 1) if hum_vals else None

        return jsonify({
            "status": "success",
            "region": region,
            "city": data["city"],
            "date": forecast_date,
            "temperature_max": daily["temperature_2m_max"][idx],
            "temperature_min": daily["temperature_2m_min"][idx],
            "humidity": humidity,
            "rainfall": daily["precipitation_sum"][idx],
            "rain_probability": daily["precipitation_probability_max"][idx],
            "wind_speed": daily["wind_speed_10m_max"][idx],
        })
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 502


@app.route("/future-risk/<region>")
def future_risk(region):
    if region not in VALID_REGIONS:
        return jsonify({"status": "error", "message": "Invalid region selected."}), 400

    try:
        weather_data = get_weather_forecast(region, past_days=31)
        forecast_df = prepare_forecast_data(weather_data, days=7)
        risk_df = calculate_environmental_risk(forecast_df.copy())
        ml_predictions = predict_future_locust_risk(region, forecast_df, weather_data=weather_data)
        risk_df["date"] = risk_df["date"].dt.strftime("%Y-%m-%d")

        records = []
        for idx, pred in enumerate(ml_predictions):
            row = risk_df.iloc[idx]
            records.append({
                "date": row["date"],
                "temp_max": _safe_float(row["temp_max"]),
                "temp_min": _safe_float(row["temp_min"]),
                "temp_mean": _safe_float(row["temp_mean"]),
                "precipitation": _safe_float(row["precipitation"]),
                "humidity": _safe_float(row["humidity"]),
                "wind_speed_max": _safe_float(row["wind_speed_max"]),
                "soil_moisture": _safe_float(row["soil_moisture"]),
                "environmental_risk_score": int(row["risk_score"]),
                "environmental_risk_level": row["risk_level"],
                "locust_probability": pred["locust_probability"],
                "regional_probability": pred["regional_probability"],
                "belt_probability": pred["belt_probability"],
                "locust_prediction": pred["prediction"],
                "locust_status": pred["locust_status"],
                "ml_risk_level": pred["risk_level"],
            })

        return jsonify({
            "status": "success",
            "data_source": "Live Open-Meteo Forecast (31-day rolling lag)",
            "region": region,
            "city": weather_data["city"],
            "forecast_days": len(records),
            "environmental_summary": {
                "high": int((risk_df["risk_level"] == "High").sum()),
                "moderate": int((risk_df["risk_level"] == "Moderate").sum()),
                "low": int((risk_df["risk_level"] == "Low").sum()),
            },
            "forecast": records,
        })
    except Exception as e:
        # Graceful climatology fallback if Open-Meteo is unreachable
        try:
            today = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None).normalize()
            rows = []
            for i in range(7):
                d = today + pd.Timedelta(days=i)
                clim = get_climatology_row(region, d.month)
                rows.append({
                    "date": d,
                    "temp_max": clim["temp_max"],
                    "temp_min": clim["temp_min"],
                    "temp_mean": clim["temp_mean"],
                    "precipitation": clim["precipitation"] / 30.0,
                    "wind_speed_max": clim["wind_speed_max"],
                    "humidity": clim["humidity"],
                    "soil_moisture": clim["soil_moisture"],
                })
            fallback_df = pd.DataFrame(rows)
            risk_df = calculate_environmental_risk(fallback_df.copy())
            ml_predictions = predict_future_locust_risk(region, fallback_df, weather_data=None)
            risk_df["date"] = risk_df["date"].dt.strftime("%Y-%m-%d")

            records = []
            for idx, pred in enumerate(ml_predictions):
                row = risk_df.iloc[idx]
                records.append({
                    "date": row["date"],
                    "temp_max": _safe_float(row["temp_max"]),
                    "temp_min": _safe_float(row["temp_min"]),
                    "temp_mean": _safe_float(row["temp_mean"]),
                    "precipitation": _safe_float(row["precipitation"]),
                    "humidity": _safe_float(row["humidity"]),
                    "wind_speed_max": _safe_float(row["wind_speed_max"]),
                    "soil_moisture": _safe_float(row["soil_moisture"]),
                    "environmental_risk_score": int(row["risk_score"]),
                    "environmental_risk_level": row["risk_level"],
                    "locust_probability": pred["locust_probability"],
                    "regional_probability": pred["regional_probability"],
                    "belt_probability": pred["belt_probability"],
                    "locust_prediction": pred["prediction"],
                    "locust_status": pred["locust_status"],
                    "ml_risk_level": pred["risk_level"],
                })

            return jsonify({
                "status": "success",
                "data_source": "Climatology Baseline (live weather unavailable)",
                "region": region,
                "city": "Ahmedabad" if region == "Gujarat" else "Jaipur",
                "forecast_days": len(records),
                "environmental_summary": {
                    "high": int((risk_df["risk_level"] == "High").sum()),
                    "moderate": int((risk_df["risk_level"] == "Moderate").sum()),
                    "low": int((risk_df["risk_level"] == "Low").sum()),
                },
                "forecast": records,
            })
        except Exception:
            return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/historical-risk/<region>/<int:year>/<int:month>")
def historical_risk(region, year, month):
    try:
        if region not in VALID_REGIONS:
            return jsonify({"status": "error", "message": "Invalid region"}), 400
        if not 1 <= month <= 12:
            return jsonify({"status": "error", "message": "Month must be between 1 and 12"}), 400

        prediction = predict_locust_risk(region=region, year=year, month=month)
        return jsonify({
            "status": "success",
            "mode": "historical" if year <= 2020 else "future_projection",
            "region": region,
            "date": f"{year}-{month:02d}",
            "target_date": f"{prediction['target_year']}-{prediction['target_month']:02d}",
            "data_source": prediction["data_source"],
            "temperature": prediction["inputs"]["temp_mean"],
            "rainfall": prediction["inputs"]["precipitation"],
            "humidity": prediction["inputs"]["humidity"],
            "wind": prediction["inputs"]["wind_speed_max"],
            "risk_level": prediction["risk_level"],
            "locust_probability": prediction["probability"],
            "regional_probability": prediction["regional_probability"],
            "belt_probability": prediction["belt_probability"],
            "locust_prediction": prediction["prediction"],
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
