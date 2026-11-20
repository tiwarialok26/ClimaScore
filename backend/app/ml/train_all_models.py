"""
ClimaScore — Comprehensive Multi-Model Training & Calibration Pipeline
Trains and validates:
- Regressors: XGBoost, Random Forest, Gradient Boosting, AdaBoost, Bagging, Voting Ensemble, Stacking Ensemble
- Classifiers: Logistic Regression, Gradient Boosting, AdaBoost, Bagging, Voting Classifier, Stacking Classifier
- Specialized Dimension Models: Flood Risk, Water Stress, Heat Risk, Terrain Risk Regressors
- Deep Learning: LSTM Recurrent Climate Forecaster
- Governance: Model Registry and Metadata persistence
"""

import os
import time
import logging
from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
import joblib

from sklearn.ensemble import (
    RandomForestRegressor, GradientBoostingRegressor, AdaBoostRegressor, BaggingRegressor,
    VotingRegressor, StackingRegressor,
    GradientBoostingClassifier, AdaBoostClassifier, BaggingClassifier,
    VotingClassifier, StackingClassifier
)
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, KFold
from sklearn.metrics import (
    mean_absolute_error, root_mean_squared_error, r2_score,
    accuracy_score, precision_score, recall_score, f1_score
)
import xgboost as xgb

from .model_registry import get_model_registry
from .lstm_forecaster import ClimateLSTMForecaster

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODEL_DIR, exist_ok=True)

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

RISK_CATEGORIES = ["Low", "Moderate", "High", "Very High"]


def categorize_risk(score: float) -> str:
    if score <= 25:
        return "Low"
    elif score <= 50:
        return "Moderate"
    elif score <= 75:
        return "High"
    else:
        return "Very High"


def generate_training_data(n_samples: int = 6000, seed: int = 42) -> pd.DataFrame:
    """Generate balanced, physically grounded synthetic climate risk dataset."""
    np.random.seed(seed)
    chunk = n_samples // 4
    dfs = []

    # 1. Low Risk
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.uniform(500, 950, chunk),
        "avg_temperature_c": np.random.uniform(14, 22, chunk),
        "groundwater_level_m": np.random.uniform(3, 8, chunk),
        "groundwater_decline_pct": np.random.uniform(0, 4, chunk),
        "elevation_m": np.random.uniform(150, 900, chunk),
        "slope_deg": np.random.uniform(2, 6, chunk),
        "distance_to_water_km": np.random.uniform(5, 14, chunk),
        "ndvi": np.random.uniform(0.42, 0.78, chunk),
        "urban_density": np.random.uniform(0.12, 0.40, chunk),
        "flood_events_5yr": np.random.randint(0, 2, chunk),
        "heavy_rain_days_yr": np.random.randint(0, 8, chunk),
        "extreme_heat_days_yr": np.random.randint(0, 10, chunk),
        "lst_c": np.random.uniform(24, 32, chunk),
    }))

    # 2. Moderate Risk
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.uniform(750, 1250, chunk),
        "avg_temperature_c": np.random.uniform(22, 26, chunk),
        "groundwater_level_m": np.random.uniform(8, 17, chunk),
        "groundwater_decline_pct": np.random.uniform(4, 11, chunk),
        "elevation_m": np.random.uniform(60, 320, chunk),
        "slope_deg": np.random.uniform(1.2, 5.0, chunk),
        "distance_to_water_km": np.random.uniform(3.0, 7.5, chunk),
        "ndvi": np.random.uniform(0.24, 0.48, chunk),
        "urban_density": np.random.uniform(0.35, 0.68, chunk),
        "flood_events_5yr": np.random.randint(1, 4, chunk),
        "heavy_rain_days_yr": np.random.randint(8, 20, chunk),
        "extreme_heat_days_yr": np.random.randint(10, 30, chunk),
        "lst_c": np.random.uniform(32, 38, chunk),
    }))

    # 3. High Risk
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.uniform(1200, 2100, chunk),
        "avg_temperature_c": np.random.uniform(26, 31, chunk),
        "groundwater_level_m": np.random.uniform(16, 29, chunk),
        "groundwater_decline_pct": np.random.uniform(11, 21, chunk),
        "elevation_m": np.random.uniform(10, 85, chunk),
        "slope_deg": np.random.choice([0.3, 0.5, 8.0, 12.0], chunk),
        "distance_to_water_km": np.random.uniform(0.8, 3.2, chunk),
        "ndvi": np.random.uniform(0.12, 0.26, chunk),
        "urban_density": np.random.uniform(0.68, 0.90, chunk),
        "flood_events_5yr": np.random.randint(4, 8, chunk),
        "heavy_rain_days_yr": np.random.randint(20, 42, chunk),
        "extreme_heat_days_yr": np.random.randint(30, 60, chunk),
        "lst_c": np.random.uniform(37, 43, chunk),
    }))

    # 4. Very High Risk
    dfs.append(pd.DataFrame({
        "annual_rainfall_mm": np.random.choice([np.random.uniform(2200, 3300), np.random.uniform(150, 420)], chunk),
        "avg_temperature_c": np.random.uniform(29, 36, chunk),
        "groundwater_level_m": np.random.uniform(27, 46, chunk),
        "groundwater_decline_pct": np.random.uniform(19, 33, chunk),
        "elevation_m": np.random.uniform(1, 25, chunk),
        "slope_deg": np.random.choice([0.1, 0.2, 17.0, 23.0], chunk),
        "distance_to_water_km": np.random.uniform(0.1, 1.2, chunk),
        "ndvi": np.random.uniform(0.04, 0.15, chunk),
        "urban_density": np.random.uniform(0.85, 1.0, chunk),
        "flood_events_5yr": np.random.randint(7, 14, chunk),
        "heavy_rain_days_yr": np.random.randint(40, 72, chunk),
        "extreme_heat_days_yr": np.random.randint(58, 96, chunk),
        "lst_c": np.random.uniform(42, 49, chunk),
    }))

    df = pd.concat(dfs, ignore_index=True)

    # Compute physical risk dimensions
    flood_scores = []
    water_scores = []
    heat_scores = []
    terrain_scores = []

    for _, row in df.iterrows():
        # Flood
        fs = 0.0
        r = row["annual_rainfall_mm"]
        if r > 2000: fs += 35
        elif r > 1200: fs += 25
        elif r > 800: fs += 15
        else: fs += 8
        fs += min(row["flood_events_5yr"] * 5, 25)
        fs += min(row["heavy_rain_days_yr"] * 0.6, 15)
        dw = row["distance_to_water_km"]
        if dw < 1: fs += 15
        elif dw < 3: fs += 10
        elif dw < 5: fs += 5
        el = row["elevation_m"]
        if el < 10: fs += 10
        elif el < 50: fs += 5
        flood_scores.append(max(0, min(100, round(fs))))

        # Water Stress
        ws = 0.0
        gw = row["groundwater_level_m"]
        if gw > 25: ws += 30
        elif gw > 15: ws += 20
        elif gw > 8: ws += 12
        else: ws += 5
        ws += min(row["groundwater_decline_pct"] * 1.8, 35)
        if r < 600: ws += 20
        elif r < 800: ws += 12
        elif r < 1000: ws += 6
        if dw > 8: ws += 10
        elif dw > 5: ws += 5
        water_scores.append(max(0, min(100, round(ws))))

        # Heat
        hs = 0.0
        t = row["avg_temperature_c"]
        if t > 28: hs += 25
        elif t > 26: hs += 18
        elif t > 24: hs += 10
        else: hs += 5
        hs += min(row["extreme_heat_days_yr"] * 0.6, 25)
        lst = row["lst_c"]
        if lst > 40: hs += 20
        elif lst > 37: hs += 12
        elif lst > 34: hs += 6
        ndvi = row["ndvi"]
        if ndvi < 0.15: hs += 15
        elif ndvi < 0.25: hs += 10
        elif ndvi < 0.35: hs += 5
        hs += min(row["urban_density"] * 15, 15)
        heat_scores.append(max(0, min(100, round(hs))))

        # Terrain
        ts = 0.0
        if el < 10: ts += 25
        elif el < 30: ts += 18
        elif el < 100: ts += 10
        else: ts += 4
        sl = row["slope_deg"]
        if sl < 0.5: ts += 20
        elif sl > 15: ts += 18
        elif sl > 8: ts += 10
        else: ts += 5
        if dw < 1: ts += 20
        elif dw < 2: ts += 12
        elif dw < 4: ts += 6
        ud = row["urban_density"]
        if ud > 0.85: ts += 15
        elif ud > 0.7: ts += 10
        elif ud > 0.5: ts += 5
        terrain_scores.append(max(0, min(100, round(ts))))

    df["flood_risk"] = flood_scores
    df["water_stress"] = water_scores
    df["heat_risk"] = heat_scores
    df["terrain_risk"] = terrain_scores

    # Weighted Composite ClimaScore
    df["overall_score"] = (
        0.35 * df["flood_risk"]
        + 0.25 * df["water_stress"]
        + 0.25 * df["heat_risk"]
        + 0.15 * df["terrain_risk"]
    ).round().clip(0, 100).astype(int)

    df["risk_category"] = df["overall_score"].apply(categorize_risk)
    return df


def train_and_evaluate_all():
    """Execute complete training and validation pipeline for all models."""
    start_time = time.time()
    logger.info("Starting ClimaScore Master Model Training Pipeline")

    # 1. Dataset Generation & Train/Test Split
    df = generate_training_data(n_samples=6000, seed=42)
    X = df[FEATURE_NAMES].values
    y_reg = df["overall_score"].values
    y_cat = df["risk_category"].values

    y_flood = df["flood_risk"].values
    y_water = df["water_stress"].values
    y_heat = df["heat_risk"].values
    y_terrain = df["terrain_risk"].values

    X_train, X_test, y_train_reg, y_test_reg = train_test_split(
        X, y_reg, test_size=0.2, random_state=42
    )
    _, _, y_train_cat, y_test_cat = train_test_split(
        X, y_cat, test_size=0.2, random_state=42
    )

    _, _, y_train_flood, y_test_flood = train_test_split(X, y_flood, test_size=0.2, random_state=42)
    _, _, y_train_water, y_test_water = train_test_split(X, y_water, test_size=0.2, random_state=42)
    _, _, y_train_heat, y_test_heat = train_test_split(X, y_heat, test_size=0.2, random_state=42)
    _, _, y_train_terrain, y_test_terrain = train_test_split(X, y_terrain, test_size=0.2, random_state=42)

    # Preprocessing
    scaler = StandardScaler()
    scaler.fit(X_train)
    joblib.dump(scaler, os.path.join(MODEL_DIR, "feature_scaler.joblib"))

    le = LabelEncoder()
    le.fit(RISK_CATEGORIES)
    joblib.dump(le, os.path.join(MODEL_DIR, "label_encoder.joblib"))

    y_train_cat_enc = le.transform(y_train_cat)
    y_test_cat_enc = le.transform(y_test_cat)

    X_train_scaled = scaler.transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    registry = get_model_registry()

    # ----------------------------------------------------
    # 2. REGRESSION MODELS (Target: overall_score 0-100)
    # ----------------------------------------------------
    logger.info("Training Core Regressors...")

    # A. XGBoost
    xgb_reg = xgb.XGBRegressor(
        n_estimators=200, max_depth=6, learning_rate=0.08,
        subsample=0.8, colsample_bytree=0.8, random_state=42, verbosity=0
    )
    xgb_reg.fit(X_train, y_train_reg)
    preds_xgb = xgb_reg.predict(X_test)
    xgb_metrics = {
        "mae": round(float(mean_absolute_error(y_test_reg, preds_xgb)), 3),
        "rmse": round(float(root_mean_squared_error(y_test_reg, preds_xgb)), 3),
        "r2": round(float(r2_score(y_test_reg, preds_xgb)), 4)
    }
    joblib.dump(xgb_reg, os.path.join(MODEL_DIR, "xgboost_risk_model.joblib"))
    registry.register_model(
        "xgboost_risk_model", "XGBoost Regressor", "2.1.0", "regression",
        "Gradient Boosting Trees", "v2-balanced", FEATURE_NAMES,
        xgb_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # B. Random Forest
    rf_reg = RandomForestRegressor(
        n_estimators=150, max_depth=10, min_samples_split=4, random_state=42, n_jobs=-1
    )
    rf_reg.fit(X_train, y_train_reg)
    preds_rf = rf_reg.predict(X_test)
    rf_metrics = {
        "mae": round(float(mean_absolute_error(y_test_reg, preds_rf)), 3),
        "rmse": round(float(root_mean_squared_error(y_test_reg, preds_rf)), 3),
        "r2": round(float(r2_score(y_test_reg, preds_rf)), 4)
    }
    joblib.dump(rf_reg, os.path.join(MODEL_DIR, "random_forest_risk_model.joblib"))
    registry.register_model(
        "random_forest_risk_model", "Random Forest Regressor", "2.1.0", "regression",
        "Bagging Ensemble of 150 Trees", "v2-balanced", FEATURE_NAMES,
        rf_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # C. Gradient Boosting Regressor (Scikit-Learn)
    gb_reg = GradientBoostingRegressor(
        n_estimators=180, learning_rate=0.08, max_depth=5, random_state=42
    )
    gb_reg.fit(X_train, y_train_reg)
    preds_gb = gb_reg.predict(X_test)
    gb_metrics = {
        "mae": round(float(mean_absolute_error(y_test_reg, preds_gb)), 3),
        "rmse": round(float(root_mean_squared_error(y_test_reg, preds_gb)), 3),
        "r2": round(float(r2_score(y_test_reg, preds_gb)), 4)
    }
    joblib.dump(gb_reg, os.path.join(MODEL_DIR, "gradient_boosting_risk_model.joblib"))
    registry.register_model(
        "gradient_boosting_risk_model", "Gradient Boosting Regressor", "2.1.0", "regression",
        "Stochastic Gradient Boosting", "v2-balanced", FEATURE_NAMES,
        gb_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # D. AdaBoost Regressor
    ada_reg = AdaBoostRegressor(
        estimator=DecisionTreeRegressor(max_depth=6),
        n_estimators=100, learning_rate=0.08, random_state=42
    )
    ada_reg.fit(X_train, y_train_reg)
    preds_ada = ada_reg.predict(X_test)
    ada_metrics = {
        "mae": round(float(mean_absolute_error(y_test_reg, preds_ada)), 3),
        "rmse": round(float(root_mean_squared_error(y_test_reg, preds_ada)), 3),
        "r2": round(float(r2_score(y_test_reg, preds_ada)), 4)
    }
    joblib.dump(ada_reg, os.path.join(MODEL_DIR, "adaboost_risk_model.joblib"))
    registry.register_model(
        "adaboost_risk_model", "AdaBoost Regressor", "2.1.0", "regression",
        "Adaptive Boosting with Depth-6 Trees", "v2-balanced", FEATURE_NAMES,
        ada_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # E. Bagging Regressor
    bag_reg = BaggingRegressor(
        estimator=DecisionTreeRegressor(max_depth=8),
        n_estimators=100, max_samples=0.85, max_features=0.85, random_state=42, n_jobs=-1
    )
    bag_reg.fit(X_train, y_train_reg)
    preds_bag = bag_reg.predict(X_test)
    bag_metrics = {
        "mae": round(float(mean_absolute_error(y_test_reg, preds_bag)), 3),
        "rmse": round(float(root_mean_squared_error(y_test_reg, preds_bag)), 3),
        "r2": round(float(r2_score(y_test_reg, preds_bag)), 4)
    }
    joblib.dump(bag_reg, os.path.join(MODEL_DIR, "bagging_risk_model.joblib"))
    registry.register_model(
        "bagging_risk_model", "Bagging Regressor", "2.1.0", "regression",
        "Bootstrap Aggregation (100 Sub-sampled Trees)", "v2-balanced", FEATURE_NAMES,
        bag_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # F. Voting Ensemble Regressor
    voting_reg = VotingRegressor(
        estimators=[
            ("xgb", xgb_reg),
            ("gb", gb_reg),
            ("rf", rf_reg),
            ("bag", bag_reg)
        ],
        weights=[0.35, 0.30, 0.20, 0.15]
    )
    voting_reg.fit(X_train, y_train_reg)
    preds_vote = voting_reg.predict(X_test)
    vote_metrics = {
        "mae": round(float(mean_absolute_error(y_test_reg, preds_vote)), 3),
        "rmse": round(float(root_mean_squared_error(y_test_reg, preds_vote)), 3),
        "r2": round(float(r2_score(y_test_reg, preds_vote)), 4)
    }
    joblib.dump(voting_reg, os.path.join(MODEL_DIR, "voting_ensemble_risk_model.joblib"))
    registry.register_model(
        "voting_ensemble_risk_model", "Voting Ensemble Regressor", "2.1.0", "regression",
        "Weighted Consensus (XGBoost 35%, GB 30%, RF 20%, Bagging 15%)", "v2-balanced", FEATURE_NAMES,
        vote_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # G. Stacking Ensemble Regressor (Champion)
    stack_reg = StackingRegressor(
        estimators=[
            ("xgb", xgb_reg),
            ("gb", gb_reg),
            ("rf", rf_reg)
        ],
        final_estimator=RidgeCV(),
        cv=5,
        n_jobs=-1
    )
    stack_reg.fit(X_train, y_train_reg)
    preds_stack = stack_reg.predict(X_test)
    stack_metrics = {
        "mae": round(float(mean_absolute_error(y_test_reg, preds_stack)), 3),
        "rmse": round(float(root_mean_squared_error(y_test_reg, preds_stack)), 3),
        "r2": round(float(r2_score(y_test_reg, preds_stack)), 4)
    }
    joblib.dump(stack_reg, os.path.join(MODEL_DIR, "stacking_ensemble_risk_model.joblib"))
    registry.register_model(
        "stacking_ensemble_risk_model", "Stacking Ensemble Regressor", "2.1.0", "regression",
        "Stacking with 5-Fold OOF Predictions & RidgeCV Meta-Learner", "v2-balanced", FEATURE_NAMES,
        stack_metrics, {"scaled": False}, "production_champion", is_champion=True
    )

    # ----------------------------------------------------
    # 3. CLASSIFICATION MODELS (Target: risk_category)
    # ----------------------------------------------------
    logger.info("Training Classification Models...")

    # A. Logistic Regression (Baseline)
    lr_clf = LogisticRegression(max_iter=1000, solver="lbfgs", C=1.0, random_state=42)
    lr_clf.fit(X_train_scaled, y_train_cat_enc)
    preds_lr = lr_clf.predict(X_test_scaled)
    lr_metrics = {
        "accuracy": round(float(accuracy_score(y_test_cat_enc, preds_lr)), 4),
        "precision_macro": round(float(precision_score(y_test_cat_enc, preds_lr, average="macro")), 4),
        "recall_macro": round(float(recall_score(y_test_cat_enc, preds_lr, average="macro")), 4),
        "f1_macro": round(float(f1_score(y_test_cat_enc, preds_lr, average="macro")), 4),
    }
    joblib.dump(lr_clf, os.path.join(MODEL_DIR, "logistic_regression_risk_model.joblib"))
    registry.register_model(
        "logistic_regression_risk_model", "Logistic Regression", "2.1.0", "classification",
        "Multinomial Softmax Linear Classifier", "v2-balanced", FEATURE_NAMES,
        lr_metrics, {"scaled": True}, "validated", is_champion=False
    )

    # B. Gradient Boosting Classifier (Champion)
    gb_clf = GradientBoostingClassifier(n_estimators=140, max_depth=4, learning_rate=0.08, random_state=42)
    gb_clf.fit(X_train, y_train_cat_enc)
    preds_gb_c = gb_clf.predict(X_test)
    gb_c_metrics = {
        "accuracy": round(float(accuracy_score(y_test_cat_enc, preds_gb_c)), 4),
        "precision_macro": round(float(precision_score(y_test_cat_enc, preds_gb_c, average="macro")), 4),
        "recall_macro": round(float(recall_score(y_test_cat_enc, preds_gb_c, average="macro")), 4),
        "f1_macro": round(float(f1_score(y_test_cat_enc, preds_gb_c, average="macro")), 4),
    }
    joblib.dump(gb_clf, os.path.join(MODEL_DIR, "gradient_boosting_classifier.joblib"))
    registry.register_model(
        "gradient_boosting_classifier", "Gradient Boosting Classifier", "2.1.0", "classification",
        "Multi-Class Gradient Boosted Decision Trees", "v2-balanced", FEATURE_NAMES,
        gb_c_metrics, {"scaled": False}, "production_champion", is_champion=True
    )

    # C. AdaBoost Classifier
    ada_clf = AdaBoostClassifier(
        estimator=DecisionTreeClassifier(max_depth=4),
        n_estimators=100, learning_rate=0.08, random_state=42
    )
    ada_clf.fit(X_train, y_train_cat_enc)
    preds_ada_c = ada_clf.predict(X_test)
    ada_c_metrics = {
        "accuracy": round(float(accuracy_score(y_test_cat_enc, preds_ada_c)), 4),
        "precision_macro": round(float(precision_score(y_test_cat_enc, preds_ada_c, average="macro")), 4),
        "recall_macro": round(float(recall_score(y_test_cat_enc, preds_ada_c, average="macro")), 4),
        "f1_macro": round(float(f1_score(y_test_cat_enc, preds_ada_c, average="macro")), 4),
    }
    joblib.dump(ada_clf, os.path.join(MODEL_DIR, "adaboost_classifier.joblib"))
    registry.register_model(
        "adaboost_classifier", "AdaBoost Classifier", "2.1.0", "classification",
        "Adaptive Boosting Multi-class", "v2-balanced", FEATURE_NAMES,
        ada_c_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # D. Bagging Classifier
    bag_clf = BaggingClassifier(
        estimator=DecisionTreeClassifier(max_depth=6),
        n_estimators=100, max_samples=0.85, max_features=0.85, random_state=42, n_jobs=-1
    )
    bag_clf.fit(X_train, y_train_cat_enc)
    preds_bag_c = bag_clf.predict(X_test)
    bag_c_metrics = {
        "accuracy": round(float(accuracy_score(y_test_cat_enc, preds_bag_c)), 4),
        "precision_macro": round(float(precision_score(y_test_cat_enc, preds_bag_c, average="macro")), 4),
        "recall_macro": round(float(recall_score(y_test_cat_enc, preds_bag_c, average="macro")), 4),
        "f1_macro": round(float(f1_score(y_test_cat_enc, preds_bag_c, average="macro")), 4),
    }
    joblib.dump(bag_clf, os.path.join(MODEL_DIR, "bagging_classifier.joblib"))
    registry.register_model(
        "bagging_classifier", "Bagging Classifier", "2.1.0", "classification",
        "Bootstrap Aggregation Ensemble (100 Trees)", "v2-balanced", FEATURE_NAMES,
        bag_c_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # E. Stacking Classifier
    stack_clf = StackingClassifier(
        estimators=[
            ("gb", gb_clf),
            ("ada", ada_clf),
            ("bag", bag_clf)
        ],
        final_estimator=LogisticRegression(max_iter=500),
        cv=5,
        n_jobs=-1
    )
    stack_clf.fit(X_train, y_train_cat_enc)
    preds_stack_c = stack_clf.predict(X_test)
    stack_c_metrics = {
        "accuracy": round(float(accuracy_score(y_test_cat_enc, preds_stack_c)), 4),
        "precision_macro": round(float(precision_score(y_test_cat_enc, preds_stack_c, average="macro")), 4),
        "recall_macro": round(float(recall_score(y_test_cat_enc, preds_stack_c, average="macro")), 4),
        "f1_macro": round(float(f1_score(y_test_cat_enc, preds_stack_c, average="macro")), 4),
    }
    joblib.dump(stack_clf, os.path.join(MODEL_DIR, "stacking_classifier.joblib"))
    registry.register_model(
        "stacking_classifier", "Stacking Classifier", "2.1.0", "classification",
        "Stacking with OOF Probability Projections & Softmax Meta-Learner", "v2-balanced", FEATURE_NAMES,
        stack_c_metrics, {"scaled": False}, "validated", is_champion=False
    )

    # ----------------------------------------------------
    # 4. DIMENSION-SPECIFIC REGRESSORS FOR HYBRID ENGINE
    # ----------------------------------------------------
    logger.info("Training Dimension-Specific Risk Models...")

    # Flood Risk Model
    flood_reg = GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42)
    flood_reg.fit(X_train, y_train_flood)
    joblib.dump(flood_reg, os.path.join(MODEL_DIR, "flood_risk_model.joblib"))
    registry.register_model(
        "flood_risk_model", "Flood Risk Estimator", "2.1.0", "dimension_regression",
        "Gradient Boosting Regressor for Hydrological Risk", "v2-balanced", FEATURE_NAMES,
        {"mae": round(float(mean_absolute_error(y_test_flood, flood_reg.predict(X_test))), 2)},
        {"scaled": False}, "production_champion", is_champion=True
    )

    # Water Stress Model
    water_reg = GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42)
    water_reg.fit(X_train, y_train_water)
    joblib.dump(water_reg, os.path.join(MODEL_DIR, "water_stress_model.joblib"))
    registry.register_model(
        "water_stress_model", "Water Stress Estimator", "2.1.0", "dimension_regression",
        "Gradient Boosting Regressor for Aquifer Depletion", "v2-balanced", FEATURE_NAMES,
        {"mae": round(float(mean_absolute_error(y_test_water, water_reg.predict(X_test))), 2)},
        {"scaled": False}, "production_champion", is_champion=True
    )

    # Heat Risk Model
    heat_reg = GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42)
    heat_reg.fit(X_train, y_train_heat)
    joblib.dump(heat_reg, os.path.join(MODEL_DIR, "heat_risk_model.joblib"))
    registry.register_model(
        "heat_risk_model", "Heat Risk Estimator", "2.1.0", "dimension_regression",
        "Gradient Boosting Regressor for Thermal Island Hazard", "v2-balanced", FEATURE_NAMES,
        {"mae": round(float(mean_absolute_error(y_test_heat, heat_reg.predict(X_test))), 2)},
        {"scaled": False}, "production_champion", is_champion=True
    )

    # Terrain Risk Model
    terrain_reg = GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42)
    terrain_reg.fit(X_train, y_train_terrain)
    joblib.dump(terrain_reg, os.path.join(MODEL_DIR, "terrain_risk_model.joblib"))
    registry.register_model(
        "terrain_risk_model", "Terrain Risk Estimator", "2.1.0", "dimension_regression",
        "Gradient Boosting Regressor for Topographic Vulnerability", "v2-balanced", FEATURE_NAMES,
        {"mae": round(float(mean_absolute_error(y_test_terrain, terrain_reg.predict(X_test))), 2)},
        {"scaled": False}, "production_champion", is_champion=True
    )

    # ----------------------------------------------------
    # 5. LSTM TIME-SERIES FORECASTER
    # ----------------------------------------------------
    logger.info("Training LSTM Climate Time-Series Forecaster...")
    from ..data.seed_data import DEMO_CLIMATE_DATA

    series_list = []
    # Extract real 6-year multi-variate series from seed locations
    for loc_id, cdata in DEMO_CLIMATE_DATA.items():
        trends = cdata.get("trends", {})
        rain = trends.get("rainfall", [])
        temp = trends.get("temperature", [])
        gw = trends.get("groundwater", [])
        if len(rain) >= 4 and len(temp) >= 4 and len(gw) >= 4:
            s_arr = np.column_stack([rain, temp, gw])
            series_list.append(s_arr)

    # Augment with physically consistent multi-annual time series
    np.random.seed(42)
    for _ in range(80):
        base_rain = np.random.uniform(500, 2200)
        base_temp = np.random.uniform(18, 32)
        base_gw = np.random.uniform(6, 30)
        t_steps = 10
        # Multi-year trajectory with seasonal variance and climate trend
        years_rain = [base_rain + np.random.normal(0, 45) for _ in range(t_steps)]
        years_temp = [base_temp + 0.05 * t + np.random.normal(0, 0.4) for t in range(t_steps)]
        years_gw = [base_gw + 0.15 * t + np.random.normal(0, 0.5) for t in range(t_steps)]
        series_list.append(np.column_stack([years_rain, years_temp, years_gw]))

    lstm_forecaster = ClimateLSTMForecaster(input_dim=3, hidden_dim=24, output_dim=3, window_size=3)
    lstm_metrics = lstm_forecaster.train_on_series(series_list, val_ratio=0.2, epochs=35)
    lstm_forecaster.save()

    registry.register_model(
        "lstm_climate_forecaster", "Climate LSTM Forecaster", "2.1.0", "timeseries",
        "Multi-Variate Recurrent LSTM Neural Network", "climate_historical_v2",
        ["annual_rainfall_mm", "avg_temperature_c", "groundwater_level_m"],
        lstm_metrics, {"window_size": 3, "scaler": "zscore_temporal"}, "production_champion", is_champion=True
    )

    # ----------------------------------------------------
    # 6. SAVE TRAINING METADATA
    # ----------------------------------------------------
    training_metadata = {
        "version": "2.1.0",
        "trained_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": {
            "n_training": len(X_train),
            "n_test": len(X_test),
            "feature_names": FEATURE_NAMES,
            "target_regression": "overall_score (0-100)",
            "target_classification": "risk_category (Low, Moderate, High, Very High)",
            "sub_dimensions": ["flood_risk", "water_stress", "heat_risk", "terrain_risk"],
        },
        "regression_results": {
            "xgboost": xgb_metrics,
            "random_forest": rf_metrics,
            "gradient_boosting": gb_metrics,
            "adaboost": ada_metrics,
            "bagging": bag_metrics,
            "voting_ensemble": vote_metrics,
            "stacking_ensemble": stack_metrics,
        },
        "classification_results": {
            "logistic_regression": lr_metrics,
            "gradient_boosting": gb_c_metrics,
            "adaboost": ada_c_metrics,
            "bagging": bag_c_metrics,
            "stacking_classifier": stack_c_metrics,
        },
        "timeseries_results": {
            "lstm_forecaster": lstm_metrics,
        },
        "dimension_models": {
            "flood_mae": flood_reg.score(X_test, y_test_flood),
            "water_mae": water_reg.score(X_test, y_test_water),
            "heat_mae": heat_reg.score(X_test, y_test_heat),
            "terrain_mae": terrain_reg.score(X_test, y_test_terrain),
        }
    }
    joblib.dump(training_metadata, os.path.join(MODEL_DIR, "training_metadata.joblib"))

    elapsed = round(time.time() - start_time, 2)
    logger.info(f"✅ Master Model Training Pipeline Completed in {elapsed}s")
    return training_metadata


if __name__ == "__main__":
    train_and_evaluate_all()
