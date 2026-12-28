# LocustGuard — Future Pest Outbreak Early Warning System

Climate-driven locust outbreak early warning platform for **Gujarat** and **Rajasthan** featuring:

- **Future Outbreak Prediction (1985–2035+)** — No longer limited to 2020. Predict any future month using leak-free dual-ensemble models, live Open-Meteo 31-day rolling lag history, and 1985–2020 monthly climatology baselines.
- **Improved Leak-Free ML Ensembles**:
  - **Regional Climate-Lag Ensemble** (`LogReg + Random Forest + Extra Trees + Gradient Boosting`, zero year leakage): **86.7% 5-Fold CV Accuracy**, **0.884 ROC-AUC**, **69.7% F1**.
  - **GLAD42 Desert-Locust Belt Ensemble** (`Random Forest + Extra Trees + HistGradientBoosting`, 9,720 consecutive region-months across 8 countries, zero year/region shortcuts): **97.3% 5-Fold CV Accuracy**, **0.878 ROC-AUC**, and **94.6% Accuracy / 95.4% Precision / 0.856 ROC-AUC** on the unseen **2013–2020** chronological holdout.
- **3D Glassmorphic Web Interface** — Perspective tilt cards, animated 3D orbital globe hero, glowing 3D risk orbs, floating ambient particles, and dark-theme Chart.js charts.
- **Satellite NDVI Monitoring** — Sentinel-2 vegetation trends (2019–2023) and interactive district-level OpenStreetMap choropleth with hover NDVI tooltips.
- **Proactive Alerts** — Automatic detection of upcoming elevated-risk windows over the next 12 months.

## Run Locally

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Retrain Models

```bash
python ml/train_future_models.py
```

This rebuilds:
- `ml/models/regional_ensemble.pkl`
- `ml/models/belt_ensemble.pkl`
- `ml/models/model_metrics.json`
- `data/processed/monthly_climatology.json`

## Deploy Free (Render / Railway)

### Option 1: Render (recommended)
1. Push this repository to GitHub.
2. Go to [render.com](https://render.com) → **New** → **Blueprint** (or **Web Service**).
3. Select the repo — Render automatically detects `render.yaml` (`pip install -r requirements.txt` and `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`).
4. Click **Deploy**.

### Option 2: Railway
1. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**.
2. Railway automatically detects `Procfile` and `requirements.txt`.
3. Add a `SECRET_KEY` environment variable and generate a public domain.

## Key Routes

- `/` — 3D Hero & next-month risk snapshot
- `/dashboard` — 12-month future outlook, live 7-day rolling forecast, verified ML metrics, climate explorer
- `/predict` — Future & custom scenario outbreak predictor (1985–2035+)
- `/ndvi` & `/map` — Sentinel-2 NDVI trends and district map
- `/alerts` — Latest saved prediction & upcoming elevated risk windows
- `/future-outlook/<region>` — JSON API for next 12 months
- `/future-risk/<region>` — JSON API for live 7-day rolling risk (with climatology fallback)
- `/api/predict` — JSON POST API for custom/future predictions
- `/model-metrics` — Live verified model validation metrics
