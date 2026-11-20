"""
ClimaScore — Unified ML & Deep Learning Prediction Engine
Loads and serves trained ensemble models:
- Regressors: XGBoost, Random Forest, Gradient Boosting, AdaBoost, Bagging, Voting, Stacking (Champion)
- Classifiers: Logistic Regression, Gradient Boosting, AdaBoost, Bagging, Stacking
- Dimension-Specific Regressors: Flood, Water Stress, Heat, Terrain
- Time-Series Forecaster: Recurrent LSTM
Gracefully handles missing features, applies consistent preprocessing, and operates deterministically.
"""

import os
import logging
from typing import Dict, Any, Optional, List, Tuple
import numpy as np

logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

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

DEFAULT_FEATURES = {
    "annual_rainfall_mm": 800,
    "avg_temperature_c": 25.0,
    "groundwater_level_m": 15.0,
    "groundwater_decline_pct": 8.0,
    "elevation_m": 100,
    "slope_deg": 2.0,
    "distance_to_water_km": 5.0,
    "ndvi": 0.25,
    "urban_density": 0.5,
    "flood_events_5yr": 2,
    "heavy_rain_days_yr": 12,
    "extreme_heat_days_yr": 25,
    "lst_c": 35.0,
}


class MLEngine:
    """Master ML and Deep Learning inference engine."""

    def __init__(self):
        # Regressors
        self.xgb_model = None
        self.rf_model = None
        self.gb_model = None
        self.ada_model = None
        self.bag_model = None
        self.voting_reg_model = None
        self.stacking_reg_model = None

        # Classifiers
        self.lr_model = None
        self.gb_clf_model = None
        self.ada_clf_model = None
        self.bag_clf_model = None
        self.stacking_clf_model = None

        # Dimension-Specific Models
        self.flood_model = None
        self.water_model = None
        self.heat_model = None
        self.terrain_model = None

        # Deep Learning
        self.lstm_forecaster = None

        # Preprocessing & Governance
        self.scaler = None
        self.label_encoder = None
        self.metadata = None
        self.registry = None
        self.is_loaded = False

        self._model_status: Dict[str, Dict[str, Any]] = {}

    def load_models(self) -> bool:
        """Load all trained model artifacts from disk."""
        try:
            import joblib
        except ImportError:
            logger.error("joblib not installed — ML engine disabled")
            return False

        loaded_count = 0

        def _safe_load(filename: str):
            p = os.path.join(MODEL_DIR, filename)
            if os.path.exists(p):
                try:
                    return joblib.load(p)
                except Exception as e:
                    logger.warning(f"Error loading {filename}: {e}")
            return None

        # 1. Regressors
        self.xgb_model = _safe_load("xgboost_risk_model.joblib")
        self.rf_model = _safe_load("random_forest_risk_model.joblib")
        self.gb_model = _safe_load("gradient_boosting_risk_model.joblib")
        self.ada_model = _safe_load("adaboost_risk_model.joblib")
        self.bag_model = _safe_load("bagging_risk_model.joblib")
        self.voting_reg_model = _safe_load("voting_ensemble_risk_model.joblib")
        self.stacking_reg_model = _safe_load("stacking_ensemble_risk_model.joblib")

        # 2. Classifiers
        self.lr_model = _safe_load("logistic_regression_risk_model.joblib")
        self.gb_clf_model = _safe_load("gradient_boosting_classifier.joblib")
        self.ada_clf_model = _safe_load("adaboost_classifier.joblib")
        self.bag_clf_model = _safe_load("bagging_classifier.joblib")
        self.stacking_clf_model = _safe_load("stacking_classifier.joblib")

        # 3. Dimension-Specific
        self.flood_model = _safe_load("flood_risk_model.joblib")
        self.water_model = _safe_load("water_stress_model.joblib")
        self.heat_model = _safe_load("heat_risk_model.joblib")
        self.terrain_model = _safe_load("terrain_risk_model.joblib")

        # 4. Preprocessors
        self.scaler = _safe_load("feature_scaler.joblib")
        self.label_encoder = _safe_load("label_encoder.joblib")
        self.metadata = _safe_load("training_metadata.joblib")

        # 5. Deep Learning Forecaster
        try:
            from .lstm_forecaster import ClimateLSTMForecaster
            self.lstm_forecaster = ClimateLSTMForecaster.load()
        except Exception as e:
            logger.warning(f"LSTM Forecaster load warning: {e}")

        # Model Registry
        try:
            from .model_registry import get_model_registry
            self.registry = get_model_registry()
        except Exception:
            self.registry = None

        models_check = [
            ("xgboost", self.xgb_model),
            ("random_forest", self.rf_model),
            ("gradient_boosting", self.gb_model),
            ("adaboost", self.ada_model),
            ("bagging", self.bag_model),
            ("voting_regressor", self.voting_reg_model),
            ("stacking_regressor", self.stacking_reg_model),
            ("logistic_regression", self.lr_model),
            ("gradient_boosting_classifier", self.gb_clf_model),
            ("adaboost_classifier", self.ada_clf_model),
            ("bagging_classifier", self.bag_clf_model),
            ("stacking_classifier", self.stacking_clf_model),
            ("flood_dimension_model", self.flood_model),
            ("water_dimension_model", self.water_model),
            ("heat_dimension_model", self.heat_model),
            ("terrain_dimension_model", self.terrain_model),
            ("lstm_forecaster", self.lstm_forecaster),
        ]

        for m_name, m_obj in models_check:
            is_ok = m_obj is not None
            if is_ok:
                loaded_count += 1
            self._model_status[m_name] = {
                "loaded": is_ok,
                "error": None if is_ok else "Artifact missing or failed to initialize"
            }

        self.is_loaded = (loaded_count > 0)
        logger.info(f"Loaded {loaded_count} ML models into active memory")
        return self.is_loaded

    def _prepare_features(self, raw_features: Dict[str, Any]) -> List[float]:
        """Strict schema extraction with fallback for missing features."""
        vec = []
        for fname in FEATURE_NAMES:
            v = raw_features.get(fname, DEFAULT_FEATURES.get(fname, 0))
            try:
                vec.append(float(v))
            except (ValueError, TypeError):
                vec.append(float(DEFAULT_FEATURES.get(fname, 0)))
        return vec

    def predict(self, raw_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run comprehensive multi-model inference.
        Returns predictions from all algorithms and ensemble consensus.
        """
        vec = self._prepare_features(raw_features)
        X = np.array([vec])
        X_scaled = self.scaler.transform(X) if self.scaler is not None else X

        result = {
            "ml_available": self.is_loaded,
            "models": {},
            "ensemble_score": None,
            "ensemble_risk_category": None,
            "production_champion": "Stacking Ensemble (5-Fold OOF RidgeCV Meta-Learner)",
        }

        scores = []

        # 1. XGBoost
        if self.xgb_model is not None:
            try:
                pred = float(self.xgb_model.predict(X)[0])
                score = int(max(0, min(100, round(pred))))
                result["models"]["xgboost"] = {
                    "name": "XGBoost",
                    "type": "Gradient Tree Boosting",
                    "task": "regression",
                    "predicted_score": score,
                    "risk_category": self._score_to_category(score),
                    "status": "active"
                }
                scores.append(score)
            except Exception as e:
                result["models"]["xgboost"] = {"name": "XGBoost", "status": "error", "error": str(e)}

        # 2. Random Forest
        if self.rf_model is not None:
            try:
                pred = float(self.rf_model.predict(X)[0])
                score = int(max(0, min(100, round(pred))))
                result["models"]["random_forest"] = {
                    "name": "Random Forest",
                    "type": "Bagging Ensemble (150 Trees)",
                    "task": "regression",
                    "predicted_score": score,
                    "risk_category": self._score_to_category(score),
                    "status": "active"
                }
                scores.append(score)
            except Exception as e:
                result["models"]["random_forest"] = {"name": "Random Forest", "status": "error", "error": str(e)}

        # 3. Gradient Boosting Regressor
        if self.gb_model is not None:
            try:
                pred = float(self.gb_model.predict(X)[0])
                score = int(max(0, min(100, round(pred))))
                result["models"]["gradient_boosting"] = {
                    "name": "Gradient Boosting",
                    "type": "Stochastic Gradient Boosting",
                    "task": "regression",
                    "predicted_score": score,
                    "risk_category": self._score_to_category(score),
                    "status": "active"
                }
                scores.append(score)
            except Exception as e:
                result["models"]["gradient_boosting"] = {"name": "Gradient Boosting", "status": "error", "error": str(e)}

        # 4. AdaBoost Regressor
        if self.ada_model is not None:
            try:
                pred = float(self.ada_model.predict(X)[0])
                score = int(max(0, min(100, round(pred))))
                result["models"]["adaboost"] = {
                    "name": "AdaBoost Regressor",
                    "type": "Adaptive Boosting",
                    "task": "regression",
                    "predicted_score": score,
                    "risk_category": self._score_to_category(score),
                    "status": "active"
                }
                scores.append(score)
            except Exception as e:
                result["models"]["adaboost"] = {"name": "AdaBoost Regressor", "status": "error", "error": str(e)}

        # 5. Bagging Regressor
        if self.bag_model is not None:
            try:
                pred = float(self.bag_model.predict(X)[0])
                score = int(max(0, min(100, round(pred))))
                result["models"]["bagging"] = {
                    "name": "Bagging Regressor",
                    "type": "Bootstrap Aggregation (100 Trees)",
                    "task": "regression",
                    "predicted_score": score,
                    "risk_category": self._score_to_category(score),
                    "status": "active"
                }
                scores.append(score)
            except Exception as e:
                result["models"]["bagging"] = {"name": "Bagging Regressor", "status": "error", "error": str(e)}

        # 6. Stacking Ensemble (Champion)
        champion_score = None
        if self.stacking_reg_model is not None:
            try:
                pred = float(self.stacking_reg_model.predict(X)[0])
                champion_score = int(max(0, min(100, round(pred))))
                result["models"]["stacking_ensemble"] = {
                    "name": "Stacking Ensemble (Production Champion)",
                    "type": "Stacking (XGB, GB, RF + RidgeCV)",
                    "task": "regression",
                    "predicted_score": champion_score,
                    "risk_category": self._score_to_category(champion_score),
                    "status": "active",
                    "is_champion": True
                }
            except Exception as e:
                result["models"]["stacking_ensemble"] = {"name": "Stacking Ensemble", "status": "error", "error": str(e)}

        # 7. Voting Ensemble
        if self.voting_reg_model is not None:
            try:
                pred = float(self.voting_reg_model.predict(X)[0])
                v_score = int(max(0, min(100, round(pred))))
                result["models"]["voting_ensemble"] = {
                    "name": "Voting Ensemble",
                    "type": "Weighted Consensus Regressor",
                    "task": "regression",
                    "predicted_score": v_score,
                    "risk_category": self._score_to_category(v_score),
                    "status": "active"
                }
            except Exception as e:
                result["models"]["voting_ensemble"] = {"name": "Voting Ensemble", "status": "error", "error": str(e)}

        # 8. Logistic Regression Classifier
        if self.lr_model is not None and self.scaler is not None:
            try:
                pred_idx = int(self.lr_model.predict(X_scaled)[0])
                proba = self.lr_model.predict_proba(X_scaled)[0]
                classes = [str(c) for c in (self.label_encoder.classes_ if self.label_encoder else ["Low", "Moderate", "High", "Very High"])]
                cat = classes[pred_idx] if pred_idx < len(classes) else "Moderate"
                result["models"]["logistic_regression"] = {
                    "name": "Logistic Regression",
                    "type": "Multinomial Softmax Linear Classifier",
                    "task": "classification",
                    "predicted_category": cat,
                    "confidence_probabilities": {c: round(float(p), 4) for c, p in zip(classes, proba)},
                    "status": "active"
                }
            except Exception as e:
                result["models"]["logistic_regression"] = {"name": "Logistic Regression", "status": "error", "error": str(e)}

        # 9. Gradient Boosting Classifier
        if self.gb_clf_model is not None:
            try:
                pred_idx = int(self.gb_clf_model.predict(X)[0])
                proba = self.gb_clf_model.predict_proba(X)[0]
                classes = [str(c) for c in (self.label_encoder.classes_ if self.label_encoder else ["Low", "Moderate", "High", "Very High"])]
                cat = classes[pred_idx] if pred_idx < len(classes) else "Moderate"
                result["models"]["gradient_boosting_classifier"] = {
                    "name": "Gradient Boosting Classifier",
                    "type": "Multi-Class Gradient Boosted Classifier",
                    "task": "classification",
                    "predicted_category": cat,
                    "confidence_probabilities": {c: round(float(p), 4) for c, p in zip(classes, proba)},
                    "status": "active"
                }
            except Exception as e:
                result["models"]["gradient_boosting_classifier"] = {"name": "Gradient Boosting Classifier", "status": "error", "error": str(e)}

        # Set final ensemble score: prefer Champion Stacking model, fallback to weighted average
        if champion_score is not None:
            result["ensemble_score"] = champion_score
            result["ensemble_risk_category"] = self._score_to_category(champion_score)
        elif scores:
            avg_score = int(round(np.mean(scores)))
            result["ensemble_score"] = avg_score
            result["ensemble_risk_category"] = self._score_to_category(avg_score)

        return result

    def predict_all_dimensions(self, raw_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Specialized dimension predictions for Hybrid Risk Engine.
        Returns predicted continuous risk score for each of the 4 dimensions.
        """
        vec = self._prepare_features(raw_features)
        X = np.array([vec])

        dims: Dict[str, float] = {}

        if self.flood_model is not None:
            dims["flood_risk"] = float(np.clip(self.flood_model.predict(X)[0], 0, 100))
        if self.water_model is not None:
            dims["water_stress"] = float(np.clip(self.water_model.predict(X)[0], 0, 100))
        if self.heat_model is not None:
            dims["heat_risk"] = float(np.clip(self.heat_model.predict(X)[0], 0, 100))
        if self.terrain_model is not None:
            dims["terrain_risk"] = float(np.clip(self.terrain_model.predict(X)[0], 0, 100))

        # Overall ensemble prediction
        overall_ens = None
        if self.stacking_reg_model is not None:
            overall_ens = float(np.clip(self.stacking_reg_model.predict(X)[0], 0, 100))
        elif self.xgb_model is not None:
            overall_ens = float(np.clip(self.xgb_model.predict(X)[0], 0, 100))

        return {
            "dimension_predictions": dims,
            "ensemble_score": overall_ens,
            "active_models": [
                k for k, v in [
                    ("flood_regressor", self.flood_model),
                    ("water_regressor", self.water_model),
                    ("heat_regressor", self.heat_model),
                    ("terrain_regressor", self.terrain_model),
                    ("stacking_ensemble", self.stacking_reg_model)
                ] if v is not None
            ]
        }

    def forecast_climate_trends(self, historical_trends: Dict[str, List[float]], steps: int = 3) -> Dict[str, Any]:
        """Generate time-series climate forecasts via LSTM model."""
        if self.lstm_forecaster is not None:
            return self.lstm_forecaster.forecast_trajectory(historical_trends, steps=steps)
        return {
            "forecast_available": False,
            "error": "LSTM Forecaster model artifact not initialized"
        }

    def _score_to_category(self, score: int) -> str:
        if score <= 25: return "Low"
        elif score <= 50: return "Moderate"
        elif score <= 75: return "High"
        else: return "Very High"

    def get_status(self) -> Dict[str, Any]:
        """Return status and registry overview."""
        reg_summary = self.registry.get_summary() if self.registry else {}
        return {
            "ml_engine_loaded": self.is_loaded,
            "models": self._model_status,
            "models_status": self._model_status,
            "total_models_active": sum(1 for v in self._model_status.values() if v.get("loaded")),
            "registry": reg_summary,
            "training_info": self.metadata.get("dataset") if self.metadata else None
        }


# Singleton instance
_ml_engine: Optional[MLEngine] = None


def get_ml_engine() -> MLEngine:
    global _ml_engine
    if _ml_engine is None:
        _ml_engine = MLEngine()
        _ml_engine.load_models()
    return _ml_engine
