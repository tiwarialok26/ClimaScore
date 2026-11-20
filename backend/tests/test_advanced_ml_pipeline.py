"""
ClimaScore — Advanced ML & Deep Learning Pipeline Tests
Validates:
- Regressors (XGBoost, RF, GB, AdaBoost, Bagging, Voting, Stacking)
- Classifiers (Logistic Regression, GB, AdaBoost, Bagging, Stacking)
- Dimension Models (Flood, Water, Heat, Terrain)
- Deep Learning LSTM Forecaster
- Hybrid Risk Engine & Old vs New Scoring Consistency
- FastAPI Endpoints
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.ml.ml_engine import get_ml_engine
from app.ml.model_registry import get_model_registry
from app.ml.lstm_forecaster import ClimateLSTMForecaster
from app.services.hybrid_risk_engine import get_hybrid_risk_engine
from app.services.climate_service import ClimateAnalysisService

client = TestClient(app)

SAMPLE_FEATURES = {
    "annual_rainfall_mm": 850.0,
    "avg_temperature_c": 26.2,
    "groundwater_level_m": 19.5,
    "groundwater_decline_pct": 14.5,
    "elevation_m": 126.0,
    "slope_deg": 1.2,
    "distance_to_water_km": 1.5,
    "ndvi": 0.22,
    "urban_density": 0.75,
    "flood_events_5yr": 4,
    "heavy_rain_days_yr": 18,
    "extreme_heat_days_yr": 46,
    "lst_c": 38.0,
}


def test_model_registry_loaded():
    """Verify registry is populated with production models and metrics."""
    reg = get_model_registry()
    summary = reg.get_summary()
    assert summary["total_registered_models"] >= 8
    assert "active_champions" in summary
    assert "regression_champion" in summary["active_champions"]


def test_ml_engine_loaded():
    """Verify all models are loaded in MLEngine."""
    engine = get_ml_engine()
    assert engine.is_loaded
    status = engine.get_status()
    assert status["total_models_active"] >= 8


def test_all_regressors_inference():
    """Verify all regression models produce valid 0-100 scores."""
    engine = get_ml_engine()
    preds = engine.predict(SAMPLE_FEATURES)
    assert preds["ml_available"]
    assert preds["ensemble_score"] is not None
    assert 0 <= preds["ensemble_score"] <= 100

    models = preds["models"]
    expected_models = ["xgboost", "random_forest", "gradient_boosting", "adaboost", "bagging", "stacking_ensemble"]
    for m in expected_models:
        if m in models:
            assert models[m]["status"] == "active"
            assert 0 <= models[m]["predicted_score"] <= 100


def test_dimension_predictions():
    """Verify dimension-specific models predict valid scores."""
    engine = get_ml_engine()
    dims = engine.predict_all_dimensions(SAMPLE_FEATURES)
    pred_dims = dims["dimension_predictions"]
    for k in ["flood_risk", "water_stress", "heat_risk", "terrain_risk"]:
        assert k in pred_dims
        assert 0 <= pred_dims[k] <= 100


def test_lstm_climate_forecaster():
    """Verify LSTM sequential forecasting generates valid multi-year projections."""
    forecaster = ClimateLSTMForecaster.load()
    assert forecaster is not None

    trends = {
        "years": [2021, 2022, 2023, 2024],
        "rainfall": [820.0, 840.0, 810.0, 830.0],
        "temperature": [25.1, 25.4, 25.6, 25.8],
        "groundwater": [14.0, 14.8, 15.2, 16.0]
    }
    res = forecaster.forecast_trajectory(trends, steps=3)
    assert res["forecast_available"]
    assert len(res["forecast_horizon_years"]) == 3
    assert len(res["forecast_rainfall_mm"]) == 3
    assert len(res["forecast_temperature_c"]) == 3
    assert len(res["forecast_groundwater_m"]) == 3


def test_hybrid_risk_engine():
    """Verify scientific hybrid fusion preserves 0-100 range and explains deltas."""
    hybrid = get_hybrid_risk_engine()
    res = hybrid.compute_hybrid_assessment(SAMPLE_FEATURES)

    assert 0 <= res["overall_score"] <= 100
    assert 0 <= res["flood_risk"] <= 100
    assert 0 <= res["water_stress"] <= 100
    assert 0 <= res["heat_risk"] <= 100
    assert 0 <= res["terrain_risk"] <= 100
    assert "score_deltas" in res
    assert "scientific_justifications" in res
    assert len(res["scientific_justifications"]) > 0


def test_api_models_endpoint():
    """Test /api/ml/models returns registry information."""
    resp = client.get("/api/ml/models")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_registered_models" in data
    assert "active_champions" in data


def test_api_compare_scoring_endpoint():
    """Test /api/ml/compare-scoring returns old vs new comparison."""
    resp = client.get("/api/ml/compare-scoring?lat=26.4499&lon=80.3319")
    assert resp.status_code == 200
    data = resp.json()
    assert "old_scoring_pipeline" in data
    assert "new_hybrid_pipeline" in data
    assert "deltas" in data
    assert "scientific_justifications" in data


def test_api_forecast_lstm_endpoint():
    """Test /api/ml/forecast/lstm endpoint."""
    payload = {
        "latitude": 26.4499,
        "longitude": 80.3319,
        "steps": 3
    }
    resp = client.post("/api/ml/forecast/lstm", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["forecast_available"]
    assert "forecast_horizon_years" in data
    assert "climate_trajectory" in data


def test_api_climate_analyze_endpoint():
    """Verify standard climate analyze continues working seamlessly."""
    payload = {
        "latitude": 26.4499,
        "longitude": 80.3319,
        "location_name": "Kanpur Test"
    }
    resp = client.post("/climate/analyze", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert 0 <= data["overall_score"] <= 100
    assert "raw_features" in data
    assert "hybrid_assessment" in data["raw_features"]
    assert data["ml_predictions"] is not None
