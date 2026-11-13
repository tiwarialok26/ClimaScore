"""
ClimaScore — ML Models Integration Tests
Validates XGBoost, Random Forest, and Logistic Regression models.
"""
import pytest
from app.ml.ml_engine import get_ml_engine
from app.models.schemas import AnalyzeRequest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_ml_engine_loaded():
    """Verify ML engine loaded all 3 trained models."""
    engine = get_ml_engine()
    assert engine.is_loaded is True
    assert engine.xgb_model is not None, "XGBoost model should be loaded"
    assert engine.rf_model is not None, "Random Forest model should be loaded"
    assert engine.lr_model is not None, "Logistic Regression model should be loaded"
    assert engine.scaler is not None, "Scaler should be loaded"


def test_ml_predictions():
    """Verify inference output structure and ranges from all 3 models."""
    engine = get_ml_engine()
    sample_features = {
        "annual_rainfall_mm": 840,
        "avg_temperature_c": 26.1,
        "groundwater_level_m": 20.8,
        "groundwater_decline_pct": 18.2,
        "elevation_m": 126,
        "slope_deg": 0.8,
        "distance_to_water_km": 1.2,
        "ndvi": 0.19,
        "urban_density": 0.72,
        "flood_events_5yr": 5,
        "heavy_rain_days_yr": 22,
        "extreme_heat_days_yr": 52,
        "lst_c": 40.2,
    }

    result = engine.predict(sample_features)

    assert result["ml_available"] is True
    assert "xgboost" in result["models"]
    assert "random_forest" in result["models"]
    assert "logistic_regression" in result["models"]

    # XGBoost checks
    xgb = result["models"]["xgboost"]
    assert 0 <= xgb["predicted_score"] <= 100
    assert xgb["risk_category"] in ["Low", "Moderate", "High", "Very High"]

    # Random Forest checks
    rf = result["models"]["random_forest"]
    assert 0 <= rf["predicted_score"] <= 100
    assert rf["risk_category"] in ["Low", "Moderate", "High", "Very High"]

    # Logistic Regression checks
    lr = result["models"]["logistic_regression"]
    assert lr["predicted_category"] in ["Low", "Moderate", "High", "Very High"]
    assert "confidence_probabilities" in lr
    assert len(lr["confidence_probabilities"]) == 4

    # Ensemble checks
    assert 0 <= result["ensemble_score"] <= 100
    assert result["ensemble_risk_category"] in ["Low", "Moderate", "High", "Very High"]


def test_ml_status_api_endpoint():
    """Verify /ml/status endpoint returns active models."""
    response = client.get("/ml/status")
    assert response.status_code == 200
    data = response.json()
    assert data["ml_engine_loaded"] is True
    assert "xgboost" in data["models"]
    assert "random_forest" in data["models"]
    assert "logistic_regression" in data["models"]
    assert data["models"]["xgboost"]["loaded"] is True
    assert data["models"]["random_forest"]["loaded"] is True
    assert data["models"]["logistic_regression"]["loaded"] is True


def test_climate_analyze_contains_ml_predictions():
    """Verify /climate/analyze endpoint response embeds ml_predictions."""
    response = client.post(
        "/climate/analyze",
        json={"latitude": 26.4499, "longitude": 80.3319, "location_name": "Kanpur"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "ml_predictions" in data
    assert data["ml_predictions"] is not None
    assert data["ml_predictions"]["ml_available"] is True
    assert "xgboost" in data["ml_predictions"]["models"]
    assert "random_forest" in data["ml_predictions"]["models"]
    assert "logistic_regression" in data["ml_predictions"]["models"]

