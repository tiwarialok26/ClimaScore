"""
ClimaScore — Tests for Advanced ML & Research Analytics Endpoints
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_research_analytics_endpoint():
    """Verify composite research analytics payload."""
    response = client.get("/api/ml/research-analytics")
    assert response.status_code == 200
    data = response.json()
    assert "evaluation_overview" in data
    assert "clustering" in data
    assert "sbm" in data
    assert "shap" in data
    assert "ablation_study" in data
    assert data["clustering"]["optimal_k"] == 4
    assert len(data["clustering"]["cluster_profiles"]) == 4


def test_clustering_endpoint():
    """Verify K-Means clustering endpoint."""
    response = client.get("/api/ml/clustering")
    assert response.status_code == 200
    data = response.json()
    assert "optimal_k" in data
    assert "elbow_curve" in data
    assert "silhouette_curve" in data
    assert len(data["elbow_curve"]) > 0
    assert len(data["silhouette_curve"]) > 0


def test_sbm_endpoint():
    """Verify SBM community detection endpoint."""
    response = client.get("/api/ml/sbm")
    assert response.status_code == 200
    data = response.json()
    assert "communities" in data
    assert "block_probability_matrix" in data
    assert data["communities"]["total_nodes"] == 28
    assert data["communities"]["total_edges"] > 0
    bpm = data["block_probability_matrix"]
    matrix = bpm["matrix"] if isinstance(bpm, dict) else bpm
    assert len(matrix) == data["communities"]["num_communities"]


def test_shap_global_endpoint():
    """Verify global SHAP feature importance endpoint."""
    response = client.get("/api/ml/shap/global")
    assert response.status_code == 200
    data = response.json()
    assert "global_feature_importance" in data
    assert len(data["global_feature_importance"]) == 13
    assert "dependence_rainfall" in data


def test_explain_instance_endpoint():
    """Verify local SHAP & LIME explanation endpoint."""
    sample_feat = {
        "annual_rainfall_mm": 840,
        "avg_temperature_c": 26.1,
        "groundwater_level_m": 20.8,
        "elevation_m": 126
    }
    response = client.post("/api/ml/explain?model_type=xgboost", json=sample_feat)
    assert response.status_code == 200
    data = response.json()
    assert "waterfall" in data
    assert "lime_rules" in data
    assert "shap_vs_lime_comparison" in data
    assert len(data["waterfall"]) == 13


def test_ablation_study_endpoint():
    """Verify controlled ablation experiments endpoint."""
    response = client.get("/api/ml/ablation")
    assert response.status_code == 200
    data = response.json()
    assert "experiments" in data
    assert len(data["experiments"]) == 4

