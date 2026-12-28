"""
Train leak-free, future-capable ensemble models for LocustGuard.

Key improvements over the original 150-row Random Forest:
1. Removes STARTYEAR and TARGET_YEAR leakage so models generalize to any future year (2026+).
2. Adds cyclical seasonal encoding (month_sin, month_cos) and climate-delta features.
3. Trains TWO complementary soft-voting ensembles:
   - Regional Ensemble (Gujarat & Rajasthan monthly weather + lag + engineered features)
   - Desert Locust Belt Ensemble (GLAD42 monthly-aggregated 9,720 region-months across
     8 belt countries — zero region shortcut, strong chronological generalization)
4. Generates monthly climatology baselines (1985-2020) for future projections when
   live Open-Meteo forecasts are outside the 16-day window or offline.
5. Saves verified CV & chronological holdout metrics to ml/models/model_metrics.json.
"""

import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    ExtraTreesClassifier,
    GradientBoostingClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
    VotingClassifier,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "processed"
RAW_DIR = ROOT / "data" / "raw"
MODEL_DIR = ROOT / "ml" / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def get_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Summer"
    if month in (6, 7, 8, 9):
        return "Monsoon"
    return "Post-Monsoon"


def build_regional_features(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["STARTMONTH"] = pd.to_numeric(d["STARTMONTH"], errors="coerce")
    d["month_sin"] = np.sin(2 * np.pi * d["STARTMONTH"] / 12)
    d["month_cos"] = np.cos(2 * np.pi * d["STARTMONTH"] / 12)
    d["temp_range"] = d["temp_max"] - d["temp_min"]
    d["rain_delta"] = d["precipitation"] - d["precipitation_previous_month"]
    d["sm_delta"] = d["soil_moisture"] - d["soil_moisture_previous_month"]
    d["temp_delta"] = d["temp_mean"] - d["temp_mean_previous_month"]
    d["humidity_delta"] = d["humidity"] - d["humidity_previous_month"]
    d["log_ppt"] = np.log1p(np.maximum(d["PPT"], 0))
    d["log_precip"] = np.log1p(np.maximum(d["precipitation"], 0))
    d["aridity_proxy"] = d["temp_mean"] / (d["humidity"].fillna(50) + 1)

    cols = [
        "REGION",
        "STARTMONTH",
        "month_sin",
        "month_cos",
        "PPT",
        "log_ppt",
        "TMAX",
        "SOILMOISTURE",
        "temp_mean",
        "temp_max",
        "temp_min",
        "temp_range",
        "precipitation",
        "log_precip",
        "wind_speed_max",
        "humidity",
        "soil_moisture",
        "season",
        "temp_mean_previous_month",
        "precipitation_previous_month",
        "wind_speed_max_previous_month",
        "humidity_previous_month",
        "soil_moisture_previous_month",
        "rain_delta",
        "sm_delta",
        "temp_delta",
        "humidity_delta",
        "aridity_proxy",
    ]
    return d[cols]


def build_belt_features(df: pd.DataFrame) -> pd.DataFrame:
    f = pd.DataFrame(index=df.index)
    for col in [
        "STARTMONTH",
        "PPT",
        "TMAX",
        "SOILMOISTURE",
        "PPT_prev",
        "TMAX_prev",
        "SOILMOISTURE_prev",
    ]:
        f[col] = pd.to_numeric(df[col], errors="coerce")
    f["month_sin"] = np.sin(2 * np.pi * f["STARTMONTH"] / 12)
    f["month_cos"] = np.cos(2 * np.pi * f["STARTMONTH"] / 12)
    f["log_ppt"] = np.log1p(np.maximum(f["PPT"].fillna(0), 0))
    f["log_ppt_prev"] = np.log1p(np.maximum(f["PPT_prev"].fillna(0), 0))
    f["sm_x_temp"] = f["SOILMOISTURE"] * f["TMAX"]
    f["ppt_delta"] = f["PPT"] - f["PPT_prev"]
    f["sm_delta"] = f["SOILMOISTURE"] - f["SOILMOISTURE_prev"]
    return f


def eval_metrics(y_true, probs, threshold=0.5):
    preds = (probs >= threshold).astype(int)
    cm = confusion_matrix(y_true, preds).tolist()
    return {
        "accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
        "confusion_matrix": cm,
        "threshold": threshold,
    }


def train_regional_ensemble():
    print("\n=== 1. TRAINING REGIONAL ENSEMBLE (NO YEAR LEAKAGE) ===")
    ew = pd.read_csv(DATA_DIR / "Locust_Early_Warning_Dataset.csv")
    X = build_regional_features(ew)
    y = ew["TARGET_LOCUSTPRESENT"].astype(int)

    cat_cols = ["REGION", "season"]
    num_cols = [c for c in X.columns if c not in cat_cols]

    preprocessor = ColumnTransformer([
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), num_cols),
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]), cat_cols),
    ])

    ensemble = VotingClassifier(
        estimators=[
            ("lr", LogisticRegression(class_weight="balanced", C=0.5, max_iter=1000, random_state=42)),
            ("rf", RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=3, class_weight="balanced", random_state=42)),
            ("et", ExtraTreesClassifier(n_estimators=300, max_depth=6, min_samples_leaf=3, class_weight="balanced", random_state=42)),
            ("gb", GradientBoostingClassifier(n_estimators=120, learning_rate=0.05, max_depth=2, subsample=0.8, random_state=42)),
        ],
        voting="soft",
    )

    pipe = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", ensemble),
    ])

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_probs = cross_val_predict(pipe, X, y, cv=skf, method="predict_proba")[:, 1]
    cv_metrics = eval_metrics(y, cv_probs, threshold=0.5)
    print(f"  5-Fold CV: Acc={cv_metrics['accuracy']:.3f} Prec={cv_metrics['precision']:.3f} Rec={cv_metrics['recall']:.3f} F1={cv_metrics['f1']:.3f} AUC={cv_metrics['roc_auc']:.3f}")

    # Individual model CV comparison for transparency
    indiv_metrics = {}
    for name, est in [
        ("Logistic Regression", LogisticRegression(class_weight="balanced", C=0.5, max_iter=1000, random_state=42)),
        ("Random Forest", RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=3, class_weight="balanced", random_state=42)),
        ("Extra Trees", ExtraTreesClassifier(n_estimators=300, max_depth=6, min_samples_leaf=3, class_weight="balanced", random_state=42)),
        ("Gradient Boosting", GradientBoostingClassifier(n_estimators=120, learning_rate=0.05, max_depth=2, subsample=0.8, random_state=42)),
    ]:
        p = Pipeline([("preprocessor", preprocessor), ("classifier", est)])
        pr = cross_val_predict(p, X, y, cv=skf, method="predict_proba")[:, 1]
        indiv_metrics[name] = eval_metrics(y, pr, threshold=0.5)

    # Fit final deployment model on full regional dataset
    pipe.fit(X, y)

    artifact = {
        "model": pipe,
        "features": list(X.columns),
        "target": "TARGET_LOCUSTPRESENT",
        "model_type": "Soft-Voting Ensemble (LogReg + RF + ExtraTrees + GB)",
        "year_leakage_removed": True,
        "cv_metrics": cv_metrics,
        "training_rows": int(len(X)),
    }
    out_path = MODEL_DIR / "regional_ensemble.pkl"
    joblib.dump(artifact, out_path)
    print(f"  Saved: {out_path}")

    return cv_metrics, indiv_metrics, int(len(X)), int(y.sum())


def train_belt_ensemble():
    print("\n=== 2. TRAINING DESERT-LOCUST BELT ENSEMBLE (GLAD42 MONTHLY) ===")
    ll = pd.read_csv(RAW_DIR / "LocustLensFinalDataset.csv")
    ll["COUNTRYNAME"] = ll["COUNTRYNAME"].astype(str).str.strip()
    ll["REGION"] = ll["REGION"].astype(str).str.strip()
    ll["y"] = (ll["LOCUSTPRESENT"].astype(str).str.strip().str.lower() == "yes").astype(int)

    belt = [
        "India",
        "Pakistan",
        "Iran",
        "Oman",
        "Saudi Arabia",
        "Yemen",
        "Afghanistan",
        "United Arab Emirates",
    ]
    b = ll[ll["COUNTRYNAME"].isin(belt)].dropna(
        subset=["STARTYEAR", "STARTMONTH", "PPT", "TMAX", "SOILMOISTURE"]
    ).copy()

    bm = b.groupby(["COUNTRYNAME", "REGION", "STARTYEAR", "STARTMONTH"], as_index=False).agg(
        PPT=("PPT", "mean"),
        TMAX=("TMAX", "mean"),
        SOILMOISTURE=("SOILMOISTURE", "mean"),
        y=("y", "max"),
    )
    bm = bm.sort_values(["COUNTRYNAME", "REGION", "STARTYEAR", "STARTMONTH"]).reset_index(drop=True)
    bm["ym"] = bm["STARTYEAR"] * 12 + bm["STARTMONTH"]
    for col in ["PPT", "TMAX", "SOILMOISTURE"]:
        prev_ym = bm.groupby(["COUNTRYNAME", "REGION"])["ym"].shift(1)
        prev_val = bm.groupby(["COUNTRYNAME", "REGION"])[col].shift(1)
        bm[f"{col}_prev"] = np.where((bm["ym"] - prev_ym) == 1, prev_val, np.nan)

    bm["next_ym"] = bm.groupby(["COUNTRYNAME", "REGION"])["ym"].shift(-1)
    bm["y_next"] = bm.groupby(["COUNTRYNAME", "REGION"])["y"].shift(-1)
    bm_next = bm[(bm["next_ym"] - bm["ym"]) == 1].copy()
    bm_next["y_next"] = bm_next["y_next"].astype(int)

    X = build_belt_features(bm_next)
    y = bm_next["y_next"]

    def make_pipe():
        return Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("classifier", VotingClassifier(
                estimators=[
                    ("rf", RandomForestClassifier(n_estimators=250, max_depth=10, min_samples_leaf=3, class_weight="balanced", random_state=42, n_jobs=-1)),
                    ("et", ExtraTreesClassifier(n_estimators=250, max_depth=12, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1)),
                    ("hgb", HistGradientBoostingClassifier(max_iter=250, max_depth=6, learning_rate=0.05, class_weight="balanced", random_state=42)),
                ],
                voting="soft",
            )),
        ])

    # 5-fold CV
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_probs = cross_val_predict(make_pipe(), X, y, cv=skf, method="predict_proba")[:, 1]
    cv_metrics = eval_metrics(y, cv_probs, threshold=0.5)
    print(f"  5-Fold CV: Acc={cv_metrics['accuracy']:.3f} Prec={cv_metrics['precision']:.3f} Rec={cv_metrics['recall']:.3f} F1={cv_metrics['f1']:.3f} AUC={cv_metrics['roc_auc']:.3f}")

    # Strict chronological holdout: train <= 2012, test 2013-2020
    tr_mask = bm_next["STARTYEAR"] <= 2012
    te_mask = bm_next["STARTYEAR"] > 2012
    chrono_pipe = make_pipe()
    chrono_pipe.fit(X[tr_mask], y[tr_mask])
    chrono_probs = chrono_pipe.predict_proba(X[te_mask])[:, 1]
    chrono_metrics = eval_metrics(y[te_mask], chrono_probs, threshold=0.5)
    print(f"  Chronological (<=2012 -> 2013-2020): Acc={chrono_metrics['accuracy']:.3f} Prec={chrono_metrics['precision']:.3f} Rec={chrono_metrics['recall']:.3f} F1={chrono_metrics['f1']:.3f} AUC={chrono_metrics['roc_auc']:.3f}")

    # Fit final model on all monthly belt records
    final_pipe = make_pipe()
    final_pipe.fit(X, y)

    artifact = {
        "model": final_pipe,
        "features": list(X.columns),
        "target": "y_next",
        "model_type": "Soft-Voting Ensemble (RF + ExtraTrees + HistGB)",
        "countries": belt,
        "year_leakage_removed": True,
        "region_leakage_removed": True,
        "cv_metrics": cv_metrics,
        "chronological_metrics": chrono_metrics,
        "training_rows": int(len(X)),
    }
    out_path = MODEL_DIR / "belt_ensemble.pkl"
    joblib.dump(artifact, out_path)
    print(f"  Saved: {out_path}")

    return cv_metrics, chrono_metrics, int(len(X)), int(y.sum()), belt


def build_monthly_climatology():
    print("\n=== 3. BUILDING MONTHLY CLIMATOLOGY BASELINES (1985-2020) ===")
    ew = pd.read_csv(DATA_DIR / "Locust_Early_Warning_Dataset.csv")
    climatology = {}

    for region in ["Gujarat", "Rajasthan"]:
        wdf = pd.read_csv(DATA_DIR / f"{region}_Weather_ML_Ready.csv")
        ew_r = ew[ew["REGION"] == region]
        climatology[region] = {}

        for m in range(1, 13):
            wm = wdf[wdf["month"] == m]
            em = ew_r[ew_r["STARTMONTH"] == m]

            # Fall back to weather columns when GLAD42 monthly subset is sparse
            ppt_val = float(em["PPT"].mean()) if not em.empty else float(wm["precipitation"].mean())
            tmax_val = float(em["TMAX"].mean()) if not em.empty else float(wm["temp_max"].mean())
            sm_val = float(em["SOILMOISTURE"].mean()) if not em.empty else float(wm["soil_moisture"].mean())

            climatology[region][str(m)] = {
                "temp_mean": round(float(wm["temp_mean"].mean()), 2),
                "temp_max": round(float(wm["temp_max"].mean()), 2),
                "temp_min": round(float(wm["temp_min"].mean()), 2),
                "precipitation": round(float(wm["precipitation"].mean()), 2),
                "wind_speed_max": round(float(wm["wind_speed_max"].mean()), 2),
                "humidity": round(float(wm["humidity"].mean()), 2),
                "soil_moisture": round(float(wm["soil_moisture"].mean()), 4),
                "season": get_season(m),
                "temp_mean_previous_month": round(float(wm["temp_mean_previous_month"].mean()), 2),
                "precipitation_previous_month": round(float(wm["precipitation_previous_month"].mean()), 2),
                "wind_speed_max_previous_month": round(float(wm["wind_speed_max_previous_month"].mean()), 2),
                "humidity_previous_month": round(float(wm["humidity_previous_month"].mean()), 2),
                "soil_moisture_previous_month": round(float(wm["soil_moisture_previous_month"].mean()), 4),
                "PPT": round(ppt_val, 2),
                "TMAX": round(tmax_val, 2),
                "SOILMOISTURE": round(sm_val, 4),
                "sample_years": int(len(wm)),
            }

    out_path = DATA_DIR / "monthly_climatology.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(climatology, f, indent=2)
    print(f"  Saved: {out_path}")


if __name__ == "__main__":
    reg_cv, reg_indiv, reg_rows, reg_pos = train_regional_ensemble()
    belt_cv, belt_chrono, belt_rows, belt_pos, belt_countries = train_belt_ensemble()
    build_monthly_climatology()

    metrics_report = {
        "regional_ensemble": {
            "name": "Regional Climate-Lag Ensemble",
            "algorithms": ["Logistic Regression", "Random Forest", "Extra Trees", "Gradient Boosting"],
            "training_rows": reg_rows,
            "positive_rows": reg_pos,
            "year_features_used": False,
            "cv_5fold": reg_cv,
            "individual_models_cv": reg_indiv,
        },
        "belt_ensemble": {
            "name": "GLAD42 Desert-Locust Belt Ensemble",
            "algorithms": ["Random Forest", "Extra Trees", "HistGradientBoosting"],
            "countries": belt_countries,
            "training_rows": belt_rows,
            "positive_rows": belt_pos,
            "year_features_used": False,
            "region_features_used": False,
            "cv_5fold": belt_cv,
            "chronological_2013_2020": belt_chrono,
        },
    }

    report_path = MODEL_DIR / "model_metrics.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(metrics_report, f, indent=2)
    print(f"\nMetrics report saved to: {report_path}")
