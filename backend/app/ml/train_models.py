"""
ClimaScore — ML Model Training Script
Trains XGBoost, Random Forest, and Logistic Regression models
on synthetic climate risk data aligned with the existing weighted engine.

Usage:
    python -m app.ml.train_models
"""
import os
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, accuracy_score, r2_score
import xgboost as xgb

# Path to save trained models
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

# Feature names used across all models
FEATURE_NAMES = [
    "annual_rainfall_mm",
    "avg_temperature_c",
    "groundwater_level_m",
    "groundwater_decline_pct",
    "elevation_m",
    "slope_deg",
    "distance_to_water_km",
    "ndvi",
    "urban_density",
    "flood_events_5yr",
    "heavy_rain_days_yr",
    "extreme_heat_days_yr",
    "lst_c",
]

# Risk category labels for classification
RISK_CATEGORIES = ["Low", "Moderate", "High", "Very High"]


def categorize_risk(score: float) -> str:
    """Categorize a 0-100 score into risk level string."""
    if score <= 25:
        return "Low"
    elif score <= 50:
        return "Moderate"
    elif score <= 75:
        return "High"
    else:
        return "Very High"


def generate_synthetic_dataset(n_samples: int = 6000, seed: int = 42) -> pd.DataFrame:
    """
    Generate synthetic climate risk training data with balanced risk profiles.
    Uses the same weighted formula logic as the existing MVP engine
    to produce ground-truth labels, ensuring model predictions
    align with the existing system.
    """
    np.random.seed(seed)
    
    # Generate balanced profiles across all risk spectrums
    dfs = []
    chunk = n_samples // 4
    
    # 1. Low risk scenarios (cool, moderate rain, stable water table, high elevation, high ndvi)
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.uniform(400, 900, chunk),
        "avg_temperature_c": np.random.uniform(12, 22, chunk),
        "groundwater_level_m": np.random.uniform(2, 7, chunk),
        "groundwater_decline_pct": np.random.uniform(0, 4, chunk),
        "elevation_m": np.random.uniform(120, 1000, chunk),
        "slope_deg": np.random.uniform(2, 6, chunk),
        "distance_to_water_km": np.random.uniform(5, 15, chunk),
        "ndvi": np.random.uniform(0.4, 0.8, chunk),
        "urban_density": np.random.uniform(0.1, 0.4, chunk),
        "flood_events_5yr": np.random.randint(0, 2, chunk),
        "heavy_rain_days_yr": np.random.randint(0, 8, chunk),
        "extreme_heat_days_yr": np.random.randint(0, 10, chunk),
        "lst_c": np.random.uniform(24, 32, chunk),
    }))
    
    # 2. Moderate risk scenarios
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.uniform(700, 1200, chunk),
        "avg_temperature_c": np.random.uniform(22, 26, chunk),
        "groundwater_level_m": np.random.uniform(7, 16, chunk),
        "groundwater_decline_pct": np.random.uniform(4, 10, chunk),
        "elevation_m": np.random.uniform(60, 300, chunk),
        "slope_deg": np.random.uniform(1, 5, chunk),
        "distance_to_water_km": np.random.uniform(3, 8, chunk),
        "ndvi": np.random.uniform(0.25, 0.5, chunk),
        "urban_density": np.random.uniform(0.3, 0.7, chunk),
        "flood_events_5yr": np.random.randint(1, 4, chunk),
        "heavy_rain_days_yr": np.random.randint(8, 20, chunk),
        "extreme_heat_days_yr": np.random.randint(10, 30, chunk),
        "lst_c": np.random.uniform(32, 38, chunk),
    }))
    
    # 3. High risk scenarios
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.uniform(1100, 2100, chunk),
        "avg_temperature_c": np.random.uniform(25, 30, chunk),
        "groundwater_level_m": np.random.uniform(15, 28, chunk),
        "groundwater_decline_pct": np.random.uniform(10, 20, chunk),
        "elevation_m": np.random.uniform(8, 80, chunk),
        "slope_deg": np.random.choice([0.3, 0.4, 8.5, 12.0], chunk),
        "distance_to_water_km": np.random.uniform(0.8, 3.5, chunk),
        "ndvi": np.random.uniform(0.12, 0.28, chunk),
        "urban_density": np.random.uniform(0.65, 0.9, chunk),
        "flood_events_5yr": np.random.randint(4, 8, chunk),
        "heavy_rain_days_yr": np.random.randint(20, 42, chunk),
        "extreme_heat_days_yr": np.random.randint(30, 60, chunk),
        "lst_c": np.random.uniform(37, 43, chunk),
    }))
    
    # 4. Very high risk scenarios (extreme floods or extreme droughts & heatwaves)
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.choice([np.random.uniform(2100, 3200), np.random.uniform(150, 400)], chunk),
        "avg_temperature_c": np.random.uniform(28, 36, chunk),
        "groundwater_level_m": np.random.uniform(26, 45, chunk),
        "groundwater_decline_pct": np.random.uniform(18, 32, chunk),
        "elevation_m": np.random.uniform(1, 25, chunk),
        "slope_deg": np.random.choice([0.1, 0.2, 18.0, 24.0], chunk),
        "distance_to_water_km": np.random.uniform(0.1, 1.2, chunk),
        "ndvi": np.random.uniform(0.04, 0.16, chunk),
        "urban_density": np.random.uniform(0.82, 1.0, chunk),
        "flood_events_5yr": np.random.randint(7, 14, chunk),
        "heavy_rain_days_yr": np.random.randint(38, 70, chunk),
        "extreme_heat_days_yr": np.random.randint(55, 95, chunk),
        "lst_c": np.random.uniform(41, 49, chunk),
    }))

    df = pd.concat(dfs, ignore_index=True)

    # Compute individual risk scores using the SAME logic as risk_engine.py
    flood_scores = []
    water_scores = []
    heat_scores = []
    terrain_scores = []

    for _, row in df.iterrows():
        # Flood risk
        fs = 0.0
        if row["annual_rainfall_mm"] > 2000:
            fs += 35
        elif row["annual_rainfall_mm"] > 1200:
            fs += 25
        elif row["annual_rainfall_mm"] > 800:
            fs += 15
        else:
            fs += 8
        fs += min(row["flood_events_5yr"] * 5, 25)
        fs += min(row["heavy_rain_days_yr"] * 0.6, 15)
        if row["distance_to_water_km"] < 1:
            fs += 15
        elif row["distance_to_water_km"] < 3:
            fs += 10
        elif row["distance_to_water_km"] < 5:
            fs += 5
        if row["elevation_m"] < 10:
            fs += 10
        elif row["elevation_m"] < 50:
            fs += 5
        flood_scores.append(max(0, min(100, round(fs))))

        # Water stress
        ws = 0.0
        if row["groundwater_level_m"] > 25:
            ws += 30
        elif row["groundwater_level_m"] > 15:
            ws += 20
        elif row["groundwater_level_m"] > 8:
            ws += 12
        else:
            ws += 5
        ws += min(row["groundwater_decline_pct"] * 1.8, 35)
        if row["annual_rainfall_mm"] < 600:
            ws += 20
        elif row["annual_rainfall_mm"] < 800:
            ws += 12
        elif row["annual_rainfall_mm"] < 1000:
            ws += 6
        if row["distance_to_water_km"] > 8:
            ws += 10
        elif row["distance_to_water_km"] > 5:
            ws += 5
        water_scores.append(max(0, min(100, round(ws))))

        # Heat risk
        hs = 0.0
        if row["avg_temperature_c"] > 28:
            hs += 25
        elif row["avg_temperature_c"] > 26:
            hs += 18
        elif row["avg_temperature_c"] > 24:
            hs += 10
        else:
            hs += 5
        hs += min(row["extreme_heat_days_yr"] * 0.6, 25)
        if row["lst_c"] > 40:
            hs += 20
        elif row["lst_c"] > 37:
            hs += 12
        elif row["lst_c"] > 34:
            hs += 6
        if row["ndvi"] < 0.15:
            hs += 15
        elif row["ndvi"] < 0.25:
            hs += 10
        elif row["ndvi"] < 0.35:
            hs += 5
        hs += min(row["urban_density"] * 15, 15)
        heat_scores.append(max(0, min(100, round(hs))))

        # Terrain risk
        ts = 0.0
        if row["elevation_m"] < 10:
            ts += 25
        elif row["elevation_m"] < 30:
            ts += 18
        elif row["elevation_m"] < 100:
            ts += 10
        else:
            ts += 4
        if row["slope_deg"] < 0.5:
            ts += 20
        elif row["slope_deg"] > 15:
            ts += 18
        elif row["slope_deg"] > 8:
            ts += 10
        else:
            ts += 5
        if row["distance_to_water_km"] < 1:
            ts += 20
        elif row["distance_to_water_km"] < 2:
            ts += 12
        elif row["distance_to_water_km"] < 4:
            ts += 6
        if row["urban_density"] > 0.85:
            ts += 15
        elif row["urban_density"] > 0.7:
            ts += 10
        elif row["urban_density"] > 0.5:
            ts += 5
        terrain_scores.append(max(0, min(100, round(ts))))

    df["flood_risk"] = flood_scores
    df["water_stress"] = water_scores
    df["heat_risk"] = heat_scores
    df["terrain_risk"] = terrain_scores

    # Overall score using the same weighted formula
    df["overall_score"] = (
        0.35 * df["flood_risk"]
        + 0.25 * df["water_stress"]
        + 0.25 * df["heat_risk"]
        + 0.15 * df["terrain_risk"]
    ).round().clip(0, 100).astype(int)

    # Risk category for classification
    df["risk_category"] = df["overall_score"].apply(categorize_risk)

    # Add small noise to overall_score for ML to learn slightly different patterns
    noise = np.random.normal(0, 2, n_samples)
    df["overall_score_noisy"] = (df["overall_score"] + noise).clip(0, 100).round().astype(int)

    return df


def train_xgboost(X_train, y_train, X_test, y_test):
    """Train XGBoost regressor for overall risk score prediction."""
    print("\n[+] Training XGBoost Regressor...")

    model = xgb.XGBRegressor(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        min_child_weight=3,
        gamma=0.1,
        reg_alpha=0.1,
        reg_lambda=1.0,
        random_state=42,
        verbosity=0,
    )

    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False,
    )

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)
    print(f"   [OK] XGBoost MAE: {mae:.2f}, R2: {r2:.4f}")

    # Save model
    model_path = os.path.join(MODEL_DIR, "xgboost_risk_model.joblib")
    joblib.dump(model, model_path)
    print(f"   [SAVED] {model_path}")

    return model, {"mae": round(mae, 2), "r2": round(r2, 4)}


def train_random_forest(X_train, y_train, X_test, y_test):
    """Train Random Forest regressor for overall risk score prediction."""
    print("\n[+] Training Random Forest Regressor...")

    model = RandomForestRegressor(
        n_estimators=150,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=3,
        max_features="sqrt",
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)
    print(f"   [OK] Random Forest MAE: {mae:.2f}, R2: {r2:.4f}")

    # Save model
    model_path = os.path.join(MODEL_DIR, "random_forest_risk_model.joblib")
    joblib.dump(model, model_path)
    print(f"   [SAVED] {model_path}")

    return model, {"mae": round(mae, 2), "r2": round(r2, 4)}


def train_logistic_regression(X_train, y_train_cat, X_test, y_test_cat, scaler):
    """Train Logistic Regression classifier for risk category prediction."""
    print("\n[+] Training Logistic Regression Classifier...")

    le = LabelEncoder()
    le.fit(RISK_CATEGORIES)
    y_train_enc = le.transform(y_train_cat)
    y_test_enc = le.transform(y_test_cat)

    # Scale features for logistic regression
    X_train_scaled = scaler.transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = LogisticRegression(
        max_iter=1000,
        solver="lbfgs",
        C=1.0,
        random_state=42,
    )

    model.fit(X_train_scaled, y_train_enc)

    preds = model.predict(X_test_scaled)
    acc = accuracy_score(y_test_enc, preds)
    print(f"   [OK] Logistic Regression Accuracy: {acc:.4f}")

    # Save model and label encoder
    model_path = os.path.join(MODEL_DIR, "logistic_regression_risk_model.joblib")
    le_path = os.path.join(MODEL_DIR, "label_encoder.joblib")
    joblib.dump(model, model_path)
    joblib.dump(le, le_path)
    print(f"   [SAVED] {model_path}")

    return model, le, {"accuracy": round(acc, 4)}


def train_all():
    """Train all ML models and save them."""
    print("=" * 60)
    print("ClimaScore ML Model Training Pipeline")
    print("=" * 60)

    # Generate dataset
    print("\n[*] Generating synthetic training dataset...")
    df = generate_synthetic_dataset(n_samples=5000)
    print(f"   Generated {len(df)} samples with {len(FEATURE_NAMES)} features")
    print(f"   Risk distribution:\n{df['risk_category'].value_counts().to_string()}")

    # Prepare features and targets
    X = df[FEATURE_NAMES].values
    y_regression = df["overall_score"].values
    y_classification = df["risk_category"].values

    # Train/test split
    X_train, X_test, y_train_reg, y_test_reg = train_test_split(
        X, y_regression, test_size=0.2, random_state=42
    )
    _, _, y_train_cat, y_test_cat = train_test_split(
        X, y_classification, test_size=0.2, random_state=42
    )

    # Scaler for logistic regression
    scaler = StandardScaler()
    scaler.fit(X_train)
    scaler_path = os.path.join(MODEL_DIR, "feature_scaler.joblib")
    joblib.dump(scaler, scaler_path)
    print(f"\n[*] Feature scaler saved: {scaler_path}")

    # Train models
    xgb_model, xgb_metrics = train_xgboost(X_train, y_train_reg, X_test, y_test_reg)
    rf_model, rf_metrics = train_random_forest(X_train, y_train_reg, X_test, y_test_reg)
    lr_model, lr_le, lr_metrics = train_logistic_regression(
        X_train, y_train_cat, X_test, y_test_cat, scaler
    )

    # Save training metadata
    metadata = {
        "feature_names": FEATURE_NAMES,
        "risk_categories": RISK_CATEGORIES,
        "n_training_samples": len(X_train),
        "n_test_samples": len(X_test),
        "models": {
            "xgboost": {
                "type": "XGBRegressor",
                "task": "regression",
                "target": "overall_score (0-100)",
                "metrics": xgb_metrics,
            },
            "random_forest": {
                "type": "RandomForestRegressor",
                "task": "regression",
                "target": "overall_score (0-100)",
                "metrics": rf_metrics,
            },
            "logistic_regression": {
                "type": "LogisticRegression",
                "task": "classification",
                "target": "risk_category (Low/Moderate/High/Very High)",
                "metrics": lr_metrics,
            },
        },
    }

    metadata_path = os.path.join(MODEL_DIR, "training_metadata.joblib")
    joblib.dump(metadata, metadata_path)

    print("\n" + "=" * 60)
    print("[SUCCESS] All models trained and saved successfully!")
    print("=" * 60)
    print(f"\n[*] Model files saved in: {MODEL_DIR}")
    print(f"   - xgboost_risk_model.joblib")
    print(f"   - random_forest_risk_model.joblib")
    print(f"   - logistic_regression_risk_model.joblib")
    print(f"   - feature_scaler.joblib")
    print(f"   - label_encoder.joblib")
    print(f"   - training_metadata.joblib")

    print(f"\n[*] Model Performance Summary:")
    print(f"   XGBoost       -> MAE: {xgb_metrics['mae']}, R2: {xgb_metrics['r2']}")
    print(f"   Random Forest -> MAE: {rf_metrics['mae']}, R2: {rf_metrics['r2']}")
    print(f"   Logistic Reg  -> Accuracy: {lr_metrics['accuracy']}")

    return metadata


if __name__ == "__main__":
    train_all()

