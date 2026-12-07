from flask import Flask, render_template

app = Flask(__name__)


# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


# DASHBOARD PAGE
@app.route('/dashboard')
def dashboard():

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
# INTERACTIVE MAP PAGE
@app.route('/map')
def map_page():
    return render_template('map.html')

@app.route('/ndvi')
def ndvi_page():
    return render_template('ndvi.html')

# START FLASK APPLICATION
if __name__ == '__main__':
    app.run(debug=True)