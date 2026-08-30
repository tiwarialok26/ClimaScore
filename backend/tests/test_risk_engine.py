"""
ClimaScore — Backend Tests
Tests for risk engine, normalization, and API
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.risk_engine import (
    calculate_overall_score, get_risk_level, clamp,
    compute_flood_risk, compute_water_stress, compute_heat_risk, compute_terrain_risk,
    generate_contributors, generate_recommendations
)
from app.models.schemas import RiskLevel


def test_clamp():
    assert clamp(50) == 50
    assert clamp(-10) == 0
    assert clamp(150) == 100
    assert clamp(0) == 0
    assert clamp(100) == 100


def test_risk_level():
    assert get_risk_level(0) == RiskLevel.LOW
    assert get_risk_level(25) == RiskLevel.LOW
    assert get_risk_level(26) == RiskLevel.MODERATE
    assert get_risk_level(50) == RiskLevel.MODERATE
    assert get_risk_level(51) == RiskLevel.HIGH
    assert get_risk_level(75) == RiskLevel.HIGH
    assert get_risk_level(76) == RiskLevel.VERY_HIGH
    assert get_risk_level(100) == RiskLevel.VERY_HIGH


def test_overall_score_deterministic():
    """Same inputs must always produce same output."""
    score1 = calculate_overall_score(68, 74, 81, 42)
    score2 = calculate_overall_score(68, 74, 81, 42)
    assert score1 == score2


def test_overall_score_formula():
    """Verify weighted formula: 0.35*flood + 0.25*water + 0.25*heat + 0.15*terrain"""
    score = calculate_overall_score(100, 100, 100, 100)
    assert score == 100

    score = calculate_overall_score(0, 0, 0, 0)
    assert score == 0

    score = calculate_overall_score(68, 74, 81, 42)
    expected = round(0.35 * 68 + 0.25 * 74 + 0.25 * 81 + 0.15 * 42)
    assert score == expected


def test_flood_risk_computation():
    features = {
        "annual_rainfall_mm": 2500,
        "flood_events_5yr": 8,
        "heavy_rain_days_yr": 40,
        "distance_to_water_km": 0.5,
        "elevation_m": 5
    }
    risk = compute_flood_risk(features)
    assert 0 <= risk <= 100
    assert risk > 70  # Should be high with these features


def test_water_stress_computation():
    features = {
        "groundwater_level_m": 35,
        "groundwater_decline_pct": 25,
        "annual_rainfall_mm": 450,
        "distance_to_water_km": 10
    }
    risk = compute_water_stress(features)
    assert 0 <= risk <= 100
    assert risk > 70  # Should be high


def test_heat_risk_computation():
    features = {
        "avg_temperature_c": 30,
        "extreme_heat_days_yr": 60,
        "lst_c": 42,
        "ndvi": 0.10,
        "urban_density": 0.90
    }
    risk = compute_heat_risk(features)
    assert 0 <= risk <= 100
    assert risk > 70  # Should be high


def test_terrain_risk_computation():
    features = {
        "elevation_m": 5,
        "slope_deg": 0.2,
        "distance_to_water_km": 0.3,
        "urban_density": 0.90
    }
    risk = compute_terrain_risk(features)
    assert 0 <= risk <= 100
    assert risk > 60  # Should be elevated


def test_low_risk_scenario():
    features = {
        "annual_rainfall_mm": 600,
        "flood_events_5yr": 0,
        "heavy_rain_days_yr": 5,
        "distance_to_water_km": 8,
        "elevation_m": 500,
        "groundwater_level_m": 5,
        "groundwater_decline_pct": 2,
        "avg_temperature_c": 22,
        "extreme_heat_days_yr": 5,
        "lst_c": 30,
        "ndvi": 0.45,
        "urban_density": 0.3,
        "slope_deg": 3
    }
    flood = compute_flood_risk(features)
    water = compute_water_stress(features)
    heat = compute_heat_risk(features)
    terrain = compute_terrain_risk(features)
    overall = calculate_overall_score(flood, water, heat, terrain)
    assert overall < 40  # Should be relatively low risk


def test_contributors():
    contributors = generate_contributors(80, 70, 85, 20, {
        "annual_rainfall_mm": 2000,
        "flood_events_5yr": 6,
        "groundwater_level_m": 20,
        "groundwater_decline_pct": 15,
        "avg_temperature_c": 28,
        "extreme_heat_days_yr": 50,
        "elevation_m": 500,
        "distance_to_water_km": 8
    })
    assert len(contributors) > 0
    # Should have negative contributors for flood, water, heat
    negatives = [c for c in contributors if c.impact == "negative"]
    assert len(negatives) >= 2


def test_recommendations():
    recs = generate_recommendations(80, 70, 85, 20)
    assert len(recs) >= 2  # flood, water, heat are above 50
    types = [r.risk_type for r in recs]
    assert "Flood Risk" in types
    assert "Heat Risk" in types


def test_recommendations_low_risk():
    recs = generate_recommendations(20, 30, 25, 15)
    assert len(recs) == 1
    assert recs[0].risk_type == "General"


if __name__ == "__main__":
    tests = [
        test_clamp,
        test_risk_level,
        test_overall_score_deterministic,
        test_overall_score_formula,
        test_flood_risk_computation,
        test_water_stress_computation,
        test_heat_risk_computation,
        test_terrain_risk_computation,
        test_low_risk_scenario,
        test_contributors,
        test_recommendations,
        test_recommendations_low_risk,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"  PASS: {test.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL: {test.__name__} — {e}")
            failed += 1
        except Exception as e:
            print(f"  ERROR: {test.__name__} — {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed out of {len(tests)}")
