"""
ClimaScore — Pydantic Schemas
Request/Response models for the API
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class RiskLevel(str, Enum):
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    VERY_HIGH = "Very High"


class DataStatus(str, Enum):
    LIVE = "live"
    CACHED = "cached"
    DEMO = "demo"
    UNAVAILABLE = "unavailable"


class EngineMode(str, Enum):
    WEIGHTED = "weighted-mvp"
    XGBOOST = "xgboost"


# --- Location ---
class LocationResult(BaseModel):
    id: str
    name: str
    name_hi: Optional[str] = None
    pin_code: Optional[str] = None
    latitude: float
    longitude: float
    state: Optional[str] = None
    state_hi: Optional[str] = None
    district: Optional[str] = None
    district_hi: Optional[str] = None
    source: DataStatus = DataStatus.DEMO


class LocationSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=200)
    type: str = Field(default="auto", pattern="^(auto|pincode|address|coordinates)$")


# --- Climate Analysis ---
class AnalyzeRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: Optional[str] = None
    pin_code: Optional[str] = None


class RiskContributor(BaseModel):
    factor: str
    factor_hi: str
    impact: str  # "positive" or "negative"
    impact_hi: str
    description: str
    description_hi: str
    value: float


class TrendData(BaseModel):
    years: List[int]
    rainfall: List[float]
    temperature: List[float]
    groundwater: List[float]
    risk_score: List[float]


class DataSourceInfo(BaseModel):
    name: str
    name_hi: str
    type: str
    type_hi: str
    data_period: str
    status: DataStatus
    confidence: int
    description: str
    description_hi: str
    url: Optional[str] = None
    retrieved_at: Optional[str] = None


class ConfidenceBreakdown(BaseModel):
    data_completeness: int
    freshness: int
    spatial_coverage: int
    overall: int


class Recommendation(BaseModel):
    risk_type: str
    risk_type_hi: str
    level: RiskLevel
    title: str
    title_hi: str
    description: str
    description_hi: str
    icon: str


class ClimateAnalysisResponse(BaseModel):
    id: str
    location: LocationResult
    overall_score: int = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    risk_level_hi: str
    flood_risk: int = Field(..., ge=0, le=100)
    water_stress: int = Field(..., ge=0, le=100)
    heat_risk: int = Field(..., ge=0, le=100)
    terrain_risk: int = Field(..., ge=0, le=100)
    confidence: ConfidenceBreakdown
    engine: EngineMode
    data_status: DataStatus
    contributors: List[RiskContributor]
    trends: TrendData
    recommendations: List[Recommendation]
    data_sources: List[DataSourceInfo]
    raw_features: Dict[str, Any]
    analyzed_at: str
    disclaimer: str
    disclaimer_hi: str


# --- Comparison ---
class CompareRequest(BaseModel):
    location_a: AnalyzeRequest
    location_b: AnalyzeRequest


class ComparisonResponse(BaseModel):
    location_a: ClimateAnalysisResponse
    location_b: ClimateAnalysisResponse
    comparison: Dict[str, Any]


# --- Dataset Upload ---
class DatasetUploadResponse(BaseModel):
    status: str
    filename: str
    rows_processed: int
    rows_valid: int
    rows_invalid: int
    warnings: List[str]
    message: str


# --- Health ---
class HealthResponse(BaseModel):
    status: str
    version: str
    mode: str
    engine: str
    demo_mode: bool
    timestamp: str
    providers: Dict[str, str]
