"""
ClimaScore — ML Prediction Engine
Loads trained models and provides ensemble predictions.
Falls back gracefully to weighted engine if models aren't available.
"""
import os
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

# Model file paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

# Feature names — must match training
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

# Default feature values (used when a feature is missing)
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
    """
    ML Ensemble Engine for climate risk prediction.
    Combines XGBoost, Random Forest, and Logistic Regression.
    """

    def __init__(self):
        self.xgb_model = None
        self.rf_model = None
        self.lr_model = None
        self.scaler = None
        self.label_encoder = None
        self.metadata = None
        self.is_loaded = False
        self._model_status = {
            "xgboost": {"loaded": False, "error": None},
            "random_forest": {"loaded": False, "error": None},
            "logistic_regression": {"loaded": False, "error": None},
        }

    def load_models(self) -> bool:
        """Load all trained models. Returns True if at least one model loaded."""
        try:
            import joblib
        except ImportError:
            logger.error("joblib not installed — ML models cannot be loaded")
            return False

        loaded_any = False

        # Load XGBoost
        try:
            xgb_path = os.path.join(MODEL_DIR, "xgboost_risk_model.joblib")
            if os.path.exists(xgb_path):
                self.xgb_model = joblib.load(xgb_path)
                self._model_status["xgboost"]["loaded"] = True
                loaded_any = True
                logger.info("✅ XGBoost model loaded")
            else:
                self._model_status["xgboost"]["error"] = "Model file not found"
        except Exception as e:
            self._model_status["xgboost"]["error"] = str(e)
            logger.warning(f"⚠️ XGBoost load failed: {e}")

        # Load Random Forest
        try:
            rf_path = os.path.join(MODEL_DIR, "random_forest_risk_model.joblib")
            if os.path.exists(rf_path):
                self.rf_model = joblib.load(rf_path)
                self._model_status["random_forest"]["loaded"] = True
                loaded_any = True
                logger.info("✅ Random Forest model loaded")
            else:
                self._model_status["random_forest"]["error"] = "Model file not found"
        except Exception as e:
            self._model_status["random_forest"]["error"] = str(e)
            logger.warning(f"⚠️ Random Forest load failed: {e}")

        # Load Logistic Regression
        try:
            lr_path = os.path.join(MODEL_DIR, "logistic_regression_risk_model.joblib")
            scaler_path = os.path.join(MODEL_DIR, "feature_scaler.joblib")
            le_path = os.path.join(MODEL_DIR, "label_encoder.joblib")

            if os.path.exists(lr_path) and os.path.exists(scaler_path):
                self.lr_model = joblib.load(lr_path)
                self.scaler = joblib.load(scaler_path)
                if os.path.exists(le_path):
                    self.label_encoder = joblib.load(le_path)
                self._model_status["logistic_regression"]["loaded"] = True
                loaded_any = True
                logger.info("✅ Logistic Regression model loaded")
            else:
                self._model_status["logistic_regression"]["error"] = "Model file not found"
        except Exception as e:
            self._model_status["logistic_regression"]["error"] = str(e)
            logger.warning(f"⚠️ Logistic Regression load failed: {e}")

        # Load metadata
        try:
            meta_path = os.path.join(MODEL_DIR, "training_metadata.joblib")
            if os.path.exists(meta_path):
                self.metadata = joblib.load(meta_path)
        except Exception:
            pass

        self.is_loaded = loaded_any
        return loaded_any

    def _prepare_features(self, raw_features: Dict[str, Any]) -> List[float]:
        """Extract and order features from raw feature dict."""
        feature_vector = []
        for fname in FEATURE_NAMES:
            val = raw_features.get(fname, DEFAULT_FEATURES.get(fname, 0))
            try:
                feature_vector.append(float(val))
            except (ValueError, TypeError):
                feature_vector.append(float(DEFAULT_FEATURES.get(fname, 0)))
        return feature_vector

    def predict(self, raw_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run ensemble ML prediction on raw climate features.
        Returns individual model predictions and ensemble result.
        """
        import numpy as np

        feature_vector = self._prepare_features(raw_features)
        X = np.array([feature_vector])

        result = {
            "ml_available": self.is_loaded,
            "models": {},
            "ensemble_score": None,
            "ensemble_risk_category": None,
        }

        scores = []

        # XGBoost prediction
        if self.xgb_model is not None:
            try:
                xgb_pred = float(self.xgb_model.predict(X)[0])
                xgb_score = int(max(0, min(100, round(xgb_pred))))
                result["models"]["xgboost"] = {
                    "name": "XGBoost",
                    "type": "Gradient Boosting",
                    "task": "regression",
                    "predicted_score": xgb_score,
                    "risk_category": self._score_to_category(xgb_score),
                    "status": "active",
                }
                scores.append(xgb_score)
            except Exception as e:
                result["models"]["xgboost"] = {
                    "name": "XGBoost",
                    "status": "error",
                    "error": str(e),
                }

        # Random Forest prediction
        if self.rf_model is not None:
            try:
                rf_pred = float(self.rf_model.predict(X)[0])
                rf_score = int(max(0, min(100, round(rf_pred))))
                result["models"]["random_forest"] = {
                    "name": "Random Forest",
                    "type": "Ensemble (Bagging)",
                    "task": "regression",
                    "predicted_score": rf_score,
                    "risk_category": self._score_to_category(rf_score),
                    "status": "active",
                }
                scores.append(rf_score)
            except Exception as e:
                result["models"]["random_forest"] = {
                    "name": "Random Forest",
                    "status": "error",
                    "error": str(e),
                }

        # Logistic Regression prediction
        if self.lr_model is not None and self.scaler is not None:
            try:
                X_scaled = self.scaler.transform(X)
                lr_pred_idx = int(self.lr_model.predict(X_scaled)[0])
                lr_proba = self.lr_model.predict_proba(X_scaled)[0]

                if self.label_encoder is not None:
                    lr_category = str(self.label_encoder.inverse_transform([lr_pred_idx])[0])
                else:
                    categories = ["Low", "Moderate", "High", "Very High"]
                    lr_category = str(categories[lr_pred_idx] if lr_pred_idx < len(categories) else "Unknown")

                # Convert category to approximate score for ensemble
                category_scores = {"Low": 15, "Moderate": 40, "High": 62, "Very High": 85}
                lr_approx_score = category_scores.get(lr_category, 50)

                classes_list = [str(c) for c in (self.label_encoder.classes_ if self.label_encoder else ["Low", "Moderate", "High", "Very High"])]
                result["models"]["logistic_regression"] = {
                    "name": "Logistic Regression",
                    "type": "Linear Classifier",
                    "task": "classification",
                    "predicted_category": lr_category,
                    "predicted_score": lr_approx_score,
                    "confidence_probabilities": {
                        cat: round(float(prob), 4)
                        for cat, prob in zip(classes_list, lr_proba)
                    },
                    "status": "active",
                }
                scores.append(lr_approx_score)
            except Exception as e:
                result["models"]["logistic_regression"] = {
                    "name": "Logistic Regression",
                    "status": "error",
                    "error": str(e),
                }

        # Ensemble: weighted average of available model scores
        if scores:
            # XGBoost gets slightly higher weight due to typically better performance
            if len(scores) == 3:
                ensemble = int(round(0.40 * scores[0] + 0.35 * scores[1] + 0.25 * scores[2]))
            elif len(scores) == 2:
                ensemble = int(round(0.55 * scores[0] + 0.45 * scores[1]))
            else:
                ensemble = scores[0]

            ensemble = max(0, min(100, ensemble))
            result["ensemble_score"] = ensemble
            result["ensemble_risk_category"] = self._score_to_category(ensemble)

        return result

    def _score_to_category(self, score: int) -> str:
        """Convert score to risk category."""
        if score <= 25:
            return "Low"
        elif score <= 50:
            return "Moderate"
        elif score <= 75:
            return "High"
        else:
            return "Very High"

    def get_status(self) -> Dict[str, Any]:
        """Get ML engine status including model info and metrics."""
        status = {
            "ml_engine_loaded": self.is_loaded,
            "models": {},
            "training_info": None,
        }

        for model_name, model_status in self._model_status.items():
            info = {
                "loaded": model_status["loaded"],
                "error": model_status["error"],
            }

            # Add metrics from metadata
            if self.metadata and model_name in self.metadata.get("models", {}):
                meta = self.metadata["models"][model_name]
                info["type"] = meta.get("type", "")
                info["task"] = meta.get("task", "")
                info["target"] = meta.get("target", "")
                info["metrics"] = meta.get("metrics", {})

            status["models"][model_name] = info

        if self.metadata:
            status["training_info"] = {
                "n_training_samples": self.metadata.get("n_training_samples"),
                "n_test_samples": self.metadata.get("n_test_samples"),
                "feature_count": len(self.metadata.get("feature_names", [])),
                "features": self.metadata.get("feature_names", []),
            }

        return status


# Singleton instance
_ml_engine: Optional[MLEngine] = None


def get_ml_engine() -> MLEngine:
    """Get or initialize the ML engine singleton."""
    global _ml_engine
    if _ml_engine is None:
        _ml_engine = MLEngine()
        _ml_engine.load_models()
    return _ml_engine

