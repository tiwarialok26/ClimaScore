"""
ClimaScore — Risk Engine Service
Implements the weighted MVP risk engine and XGBoost integration.
"""
import math
from typing import Dict, Any, List, Tuple
from ..models.schemas import RiskLevel, RiskContributor, Recommendation, EngineMode


# Default weights — configurable
DEFAULT_WEIGHTS = {
    "flood": 0.35,
    "water": 0.25,
    "heat": 0.25,
    "terrain": 0.15
}


def get_risk_level(score: int) -> RiskLevel:
    """Categorize a 0-100 score into risk level."""
    if score <= 25:
        return RiskLevel.LOW
    elif score <= 50:
        return RiskLevel.MODERATE
    elif score <= 75:
        return RiskLevel.HIGH
    else:
        return RiskLevel.VERY_HIGH


def get_risk_level_hi(level: RiskLevel) -> str:
    """Hindi translation for risk levels."""
    mapping = {
        RiskLevel.LOW: "कम जोखिम",
        RiskLevel.MODERATE: "मध्यम जोखिम",
        RiskLevel.HIGH: "उच्च जोखिम",
        RiskLevel.VERY_HIGH: "बहुत उच्च जोखिम"
    }
    return mapping.get(level, "अज्ञात")


def clamp(value: float, min_val: float = 0, max_val: float = 100) -> int:
    """Clamp a value between min and max, return as int."""
    return int(max(min_val, min(max_val, round(value))))


def calculate_overall_score(
    flood_risk: int,
    water_stress: int,
    heat_risk: int,
    terrain_risk: int,
    weights: Dict[str, float] = None
) -> int:
    """
    Calculate overall climate risk score using weighted formula.
    Deterministic for the same inputs.
    """
    w = weights or DEFAULT_WEIGHTS
    score = (
        w["flood"] * flood_risk +
        w["water"] * water_stress +
        w["heat"] * heat_risk +
        w["terrain"] * terrain_risk
    )
    return clamp(score)


def compute_flood_risk(features: Dict[str, Any]) -> int:
    """Compute flood risk score from environmental features."""
    score = 0.0
    rainfall = features.get("annual_rainfall_mm", 800)
    if rainfall > 2000:
        score += 35
    elif rainfall > 1200:
        score += 25
    elif rainfall > 800:
        score += 15
    else:
        score += 8

    flood_events = features.get("flood_events_5yr", 0)
    score += min(flood_events * 5, 25)

    heavy_rain = features.get("heavy_rain_days_yr", 10)
    score += min(heavy_rain * 0.6, 15)

    dist_water = features.get("distance_to_water_km", 5)
    if dist_water < 1:
        score += 15
    elif dist_water < 3:
        score += 10
    elif dist_water < 5:
        score += 5

    elevation = features.get("elevation_m", 100)
    if elevation < 10:
        score += 10
    elif elevation < 50:
        score += 5

    return clamp(score)


def compute_water_stress(features: Dict[str, Any]) -> int:
    """Compute water stress score from environmental features."""
    score = 0.0
    gw_level = features.get("groundwater_level_m", 10)
    if gw_level > 25:
        score += 30
    elif gw_level > 15:
        score += 20
    elif gw_level > 8:
        score += 12
    else:
        score += 5

    decline = features.get("groundwater_decline_pct", 5)
    score += min(decline * 1.8, 35)

    rainfall = features.get("annual_rainfall_mm", 800)
    if rainfall < 600:
        score += 20
    elif rainfall < 800:
        score += 12
    elif rainfall < 1000:
        score += 6

    dist_water = features.get("distance_to_water_km", 5)
    if dist_water > 8:
        score += 10
    elif dist_water > 5:
        score += 5

    return clamp(score)


def compute_heat_risk(features: Dict[str, Any]) -> int:
    """Compute heat risk score from environmental features."""
    score = 0.0
    temp = features.get("avg_temperature_c", 25)
    if temp > 28:
        score += 25
    elif temp > 26:
        score += 18
    elif temp > 24:
        score += 10
    else:
        score += 5

    extreme_days = features.get("extreme_heat_days_yr", 20)
    score += min(extreme_days * 0.6, 25)

    lst = features.get("lst_c", 35)
    if lst > 40:
        score += 20
    elif lst > 37:
        score += 12
    elif lst > 34:
        score += 6

    ndvi = features.get("ndvi", 0.3)
    if ndvi < 0.15:
        score += 15
    elif ndvi < 0.25:
        score += 10
    elif ndvi < 0.35:
        score += 5

    urban = features.get("urban_density", 0.5)
    score += min(urban * 15, 15)

    return clamp(score)


def compute_terrain_risk(features: Dict[str, Any]) -> int:
    """Compute terrain risk score from environmental features."""
    score = 0.0
    elevation = features.get("elevation_m", 100)
    if elevation < 10:
        score += 25
    elif elevation < 30:
        score += 18
    elif elevation < 100:
        score += 10
    else:
        score += 4

    slope = features.get("slope_deg", 2)
    if slope < 0.5:
        score += 20  # very flat = poor drainage
    elif slope > 15:
        score += 18  # steep = landslide risk
    elif slope > 8:
        score += 10
    else:
        score += 5

    dist_water = features.get("distance_to_water_km", 5)
    if dist_water < 1:
        score += 20
    elif dist_water < 2:
        score += 12
    elif dist_water < 4:
        score += 6

    urban = features.get("urban_density", 0.5)
    if urban > 0.85:
        score += 15
    elif urban > 0.7:
        score += 10
    elif urban > 0.5:
        score += 5

    return clamp(score)


def generate_contributors(
    flood: int, water: int, heat: int, terrain: int,
    features: Dict[str, Any]
) -> List[RiskContributor]:
    """Generate explainable risk contributors."""
    contributors = []

    # Flood contributors
    if flood >= 60:
        contributors.append(RiskContributor(
            factor="Flood Exposure",
            factor_hi="बाढ़ जोखिम",
            impact="negative",
            impact_hi="नकारात्मक",
            description=f"Significant flood risk due to {features.get('annual_rainfall_mm', 'N/A')}mm annual rainfall and {features.get('flood_events_5yr', 'N/A')} flood events in past 5 years.",
            description_hi=f"{features.get('annual_rainfall_mm', 'N/A')}mm वार्षिक वर्षा और पिछले 5 वर्षों में {features.get('flood_events_5yr', 'N/A')} बाढ़ घटनाओं के कारण महत्वपूर्ण बाढ़ जोखिम।",
            value=flood
        ))
    elif flood <= 35:
        contributors.append(RiskContributor(
            factor="Flood Protection",
            factor_hi="बाढ़ सुरक्षा",
            impact="positive",
            impact_hi="सकारात्मक",
            description="Low flood exposure based on rainfall patterns and location characteristics.",
            description_hi="वर्षा पैटर्न और स्थान विशेषताओं के आधार पर कम बाढ़ जोखिम।",
            value=flood
        ))

    # Water stress contributors
    if water >= 60:
        contributors.append(RiskContributor(
            factor="Water Stress",
            factor_hi="जल तनाव",
            impact="negative",
            impact_hi="नकारात्मक",
            description=f"Groundwater at {features.get('groundwater_level_m', 'N/A')}m depth with {features.get('groundwater_decline_pct', 'N/A')}% decline trend indicates water stress.",
            description_hi=f"भूजल {features.get('groundwater_level_m', 'N/A')}m गहराई पर {features.get('groundwater_decline_pct', 'N/A')}% गिरावट प्रवृत्ति के साथ जल तनाव दर्शाता है।",
            value=water
        ))
    elif water <= 35:
        contributors.append(RiskContributor(
            factor="Water Availability",
            factor_hi="जल उपलब्धता",
            impact="positive",
            impact_hi="सकारात्मक",
            description="Adequate groundwater levels and stable water supply indicators.",
            description_hi="पर्याप्त भूजल स्तर और स्थिर जल आपूर्ति संकेतक।",
            value=water
        ))

    # Heat contributors
    if heat >= 60:
        contributors.append(RiskContributor(
            factor="Heat Exposure",
            factor_hi="गर्मी का जोखिम",
            impact="negative",
            impact_hi="नकारात्मक",
            description=f"Average temperature of {features.get('avg_temperature_c', 'N/A')}°C with {features.get('extreme_heat_days_yr', 'N/A')} extreme heat days per year.",
            description_hi=f"प्रति वर्ष {features.get('extreme_heat_days_yr', 'N/A')} अत्यधिक गर्मी के दिनों के साथ {features.get('avg_temperature_c', 'N/A')}°C औसत तापमान।",
            value=heat
        ))
    elif heat <= 35:
        contributors.append(RiskContributor(
            factor="Temperature Conditions",
            factor_hi="तापमान स्थिति",
            impact="positive",
            impact_hi="सकारात्मक",
            description="Moderate temperature conditions with lower heat stress.",
            description_hi="कम गर्मी के तनाव के साथ मध्यम तापमान की स्थिति।",
            value=heat
        ))

    # Terrain contributors
    if terrain >= 50:
        contributors.append(RiskContributor(
            factor="Terrain Vulnerability",
            factor_hi="भूभाग जोखिम",
            impact="negative",
            impact_hi="नकारात्मक",
            description=f"Elevation of {features.get('elevation_m', 'N/A')}m and proximity to water ({features.get('distance_to_water_km', 'N/A')}km) increase terrain vulnerability.",
            description_hi=f"{features.get('elevation_m', 'N/A')}m ऊँचाई और पानी से निकटता ({features.get('distance_to_water_km', 'N/A')}km) भूभाग जोखिम बढ़ाती है।",
            value=terrain
        ))
    elif terrain <= 30:
        contributors.append(RiskContributor(
            factor="Terrain Advantage",
            factor_hi="भूभाग लाभ",
            impact="positive",
            impact_hi="सकारात्मक",
            description="Favorable terrain with adequate elevation and drainage characteristics.",
            description_hi="पर्याप्त ऊँचाई और जल निकासी विशेषताओं वाला अनुकूल भूभाग।",
            value=terrain
        ))

    return contributors


def generate_recommendations(
    flood: int, water: int, heat: int, terrain: int
) -> List[Recommendation]:
    """Generate actionable recommendations based on risk values."""
    recs = []

    if flood >= 50:
        level = get_risk_level(flood)
        recs.append(Recommendation(
            risk_type="Flood Risk",
            risk_type_hi="बाढ़ जोखिम",
            level=level,
            title="Review Flood Exposure",
            title_hi="बाढ़ जोखिम की समीक्षा करें",
            description="Review local drainage infrastructure, historical flood records, and building elevation before making a property decision. Consider flood insurance options.",
            description_hi="संपत्ति का निर्णय लेने से पहले स्थानीय जल निकासी बुनियादी ढांचे, ऐतिहासिक बाढ़ रिकॉर्ड और भवन की ऊँचाई की समीक्षा करें। बाढ़ बीमा विकल्पों पर विचार करें।",
            icon="droplets"
        ))

    if water >= 50:
        level = get_risk_level(water)
        recs.append(Recommendation(
            risk_type="Water Stress",
            risk_type_hi="जल तनाव",
            level=level,
            title="Assess Water Supply",
            title_hi="जल आपूर्ति का आकलन करें",
            description="Review groundwater availability and long-term water supply arrangements. Consider rainwater harvesting and water conservation measures.",
            description_hi="भूजल उपलब्धता और दीर्घकालिक जल आपूर्ति व्यवस्था की समीक्षा करें। वर्षा जल संचयन और जल संरक्षण उपायों पर विचार करें।",
            icon="droplet"
        ))

    if heat >= 50:
        level = get_risk_level(heat)
        recs.append(Recommendation(
            risk_type="Heat Risk",
            risk_type_hi="गर्मी का जोखिम",
            level=level,
            title="Evaluate Heat Conditions",
            title_hi="गर्मी की स्थिति का मूल्यांकन करें",
            description="Consider urban heat exposure, shade availability, ventilation, and green-cover conditions. Evaluate energy costs for cooling.",
            description_hi="शहरी गर्मी के जोखिम, छाया उपलब्धता, वेंटिलेशन, और हरियाली की स्थिति पर विचार करें। शीतलन के लिए ऊर्जा लागत का मूल्यांकन करें।",
            icon="thermometer"
        ))

    if terrain >= 50:
        level = get_risk_level(terrain)
        recs.append(Recommendation(
            risk_type="Terrain Risk",
            risk_type_hi="भूभाग जोखिम",
            level=level,
            title="Check Terrain Conditions",
            title_hi="भूभाग की स्थिति जाँचें",
            description="Review local elevation, drainage characteristics, and soil stability. Assess proximity to water bodies and flood plains.",
            description_hi="स्थानीय ऊँचाई, जल निकासी विशेषताओं और मिट्टी की स्थिरता की समीक्षा करें। जल निकायों और बाढ़ के मैदानों से निकटता का आकलन करें।",
            icon="mountain"
        ))

    if not recs:
        recs.append(Recommendation(
            risk_type="General",
            risk_type_hi="सामान्य",
            level=RiskLevel.LOW,
            title="Low Climate Risk",
            title_hi="कम जलवायु जोखिम",
            description="This location shows lower climate risk indicators. Standard precautions and due diligence are still recommended for any property decision.",
            description_hi="यह स्थान कम जलवायु जोखिम संकेतक दर्शाता है। किसी भी संपत्ति निर्णय के लिए मानक सावधानियाँ और उचित जाँच अभी भी अनुशंसित है।",
            icon="shield-check"
        ))

    return recs


def calculate_confidence(data_status: str, features: Dict[str, Any]) -> Dict[str, int]:
    """Calculate data confidence breakdown."""
    if data_status == "demo":
        return {
            "data_completeness": 90,
            "freshness": 75,
            "spatial_coverage": 80,
            "overall": 82
        }

    completeness = 0
    expected_fields = [
        "annual_rainfall_mm", "avg_temperature_c", "groundwater_level_m",
        "elevation_m", "distance_to_water_km", "ndvi", "urban_density"
    ]
    present = sum(1 for f in expected_fields if f in features and features[f] is not None)
    completeness = int((present / len(expected_fields)) * 100)

    freshness = 85
    spatial_coverage = 80
    overall = int(0.4 * completeness + 0.3 * freshness + 0.3 * spatial_coverage)

    return {
        "data_completeness": completeness,
        "freshness": freshness,
        "spatial_coverage": spatial_coverage,
        "overall": overall
    }
