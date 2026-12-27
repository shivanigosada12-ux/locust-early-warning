from services.prediction_services import predict_locust_risk
from flask import Flask, render_template, jsonify, request
from ndvi_map import generate_ndvi_map
import pandas as pd
import os

app = Flask(__name__)
# LOAD HISTORICAL WEATHER DATASETS

DATA_DIR = os.path.join(app.root_path, "data", "processed")

gujarat_weather = pd.read_csv(
    os.path.join(DATA_DIR, "Gujarat_Weather_ML_Ready.csv")
)

rajasthan_weather = pd.read_csv(
    os.path.join(DATA_DIR, "Rajasthan_Weather_ML_Ready.csv")
)
# LOAD NDVI DATASET

NDVI_FILE = os.path.join(
    DATA_DIR, "ndvi", "ndvi_2019_2023.csv"
)

ndvi_data = pd.read_csv(NDVI_FILE)

ndvi_data.columns = ndvi_data.columns.str.strip().str.lower()

print("NDVI data loaded:", ndvi_data.shape)

print("Gujarat weather data loaded:", gujarat_weather.shape)
print("Rajasthan weather data loaded:", rajasthan_weather.shape)

# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')
# HISTORICAL WEATHER DATA API

@app.route('/historical-weather')
def historical_weather():

    location = request.args.get('location', 'Gujarat')
    year = request.args.get('year', 'all')
    metric = request.args.get('metric', 'temperature')

    datasets = {
        'Gujarat': gujarat_weather,
        'Rajasthan': rajasthan_weather
    }

    columns = {
        'temperature': 'temp_mean',
        'rainfall': 'precipitation',
        'humidity': 'humidity',
        'wind': 'wind_speed_max'
    }

    if location not in datasets or metric not in columns:
        return jsonify({'error': 'Invalid selection'}), 400

    df = datasets[location].copy()

    if year != 'all':
        df = df[df['year'] == int(year)]

    result = {
        'labels': [
            f"{int(row.year)}-{int(row.month):02d}"
            for row in df.itertuples()
        ],
        'values': df[columns[metric]].tolist(),

        'summary': {
            'temperature': round(df['temp_mean'].mean(), 1),
            'rainfall': round(df['precipitation'].mean(), 1),
            'humidity': round(df['humidity'].mean(), 1),
            'wind': round(df['wind_speed_max'].mean(), 1)
        }
    }

    return jsonify(result)
# NDVI DATA API

@app.route('/ndvi-data')
def get_ndvi_data():

    location = request.args.get('location', 'Gujarat')
    year = request.args.get('year', 'all')

    if location not in ['Gujarat', 'Rajasthan']:
        return jsonify({'error': 'Invalid location'}), 400

    df = ndvi_data[
        ndvi_data['state'].str.lower() == location.lower()
    ].copy()

    if year != 'all':
        df = df[df['year'] == int(year)]

    monthly_ndvi = (
        df.groupby('month')['ndvi']
        .mean()
        .reindex(range(1, 13))
    )

    values = [
        None if pd.isna(value) else round(float(value), 4)
        for value in monthly_ndvi
    ]

    result = {
        'labels': list(range(1, 13)),
        'values': values
    }

    return jsonify(result)

# DASHBOARD PAGE

# DASHBOARD PAGE WITH ML PREDICTION
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():

    result = None
    error = None
    location = request.form.get('region', 'Gujarat')

    if request.method == 'POST':
        try:
            result = predict_locust_risk(
                region=location,
                year=int(request.form['year']),
                month=int(request.form['month']),
                ppt=float(request.form['ppt']),
                tmax=float(request.form['tmax']),
                soilmoisture=float(request.form['soilmoisture'])
            )
        except Exception as e:
            error = str(e)

    risk_level = 'Not Available'
    risk_probability = '--'

    if result:
        risk_probability = result['probability']

        if result['probability'] < 30:
            risk_level = 'Low Risk'
        elif result['probability'] < 60:
            risk_level = 'Moderate Risk'
        else:
            risk_level = 'High Risk'

    return render_template(
        'dashboard.html',
        location=location,
        temperature='--',
        humidity='--',
        rainfall='--',
        wind_speed='--',
        ndvi='--',
        risk_level=risk_level,
        risk_probability=risk_probability,
        prediction_date='Model prediction',
        result=result,
        error=error
    )


    return render_template(
        'dashboard.html',
        location='Gujarat / Rajasthan',
        temperature='--',
        humidity='--',
        rainfall='--',
        wind_speed='--',
        ndvi='--',
        risk_level='Not Available',
        risk_probability='--',
        prediction_date='Not Available'
    )


# ALERTS PAGE
@app.route('/alerts')
def alerts():

    return render_template(
        'alerts.html',
        alerts=[]
    )
@app.route('/map')
def map_page():

    location = request.args.get("location", "Gujarat")
    year = request.args.get("year", "2023")

    if location not in ["Gujarat", "Rajasthan"]:
        location = "Gujarat"

    if year not in ["2019", "2020", "2021", "2022", "2023", "all"]:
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

@app.route('/ndvi')
def ndvi_page():
    return render_template('ndvi.html')
# LOCUST ML PREDICTION PAGE
@app.route('/predict', methods=['GET', 'POST'])
def predict():

    result = None
    error = None

    if request.method == 'POST':
        try:
            region = request.form['region']
            year = int(request.form['year'])
            month = int(request.form['month'])
            ppt = float(request.form['ppt'])
            tmax = float(request.form['tmax'])
            soilmoisture = float(request.form['soilmoisture'])

            if region not in ['Gujarat', 'Rajasthan']:
                raise ValueError("Select a valid region.")

            if not 1 <= month <= 12:
                raise ValueError("Month must be between 1 and 12.")

            result = predict_locust_risk(
                region=region,
                year=year,
                month=month,
                ppt=ppt,
                tmax=tmax,
                soilmoisture=soilmoisture
            )

        except Exception as e:
            error = str(e)

    return render_template(
        'predict.html',
        result=result,
        error=error
    )
# START FLASK APPLICATION
if __name__ == '__main__':
    app.run(debug=True)