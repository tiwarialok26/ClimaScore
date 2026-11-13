// ClimaScore — Type Definitions

export type RiskLevel = 'Low' | 'Moderate' | 'High' | 'Very High';
export type DataStatus = 'live' | 'cached' | 'demo' | 'unavailable';
export type EngineMode = 'weighted-mvp' | 'xgboost' | 'random-forest' | 'logistic-regression' | 'ml-ensemble';

export interface MLModelPrediction {
  name: string;
  type?: string;
  task?: string;
  predicted_score?: number;
  predicted_category?: string;
  risk_category?: string;
  confidence_probabilities?: Record<string, number>;
  status: string;
  error?: string;
}

export interface MLPredictionResult {
  ml_available: boolean;
  ensemble_score?: number;
  ensemble_risk_category?: string;
  models: Record<string, MLModelPrediction>;
}

export interface LocationResult {
  id: string;
  name: string;
  name_hi?: string;
  pin_code?: string;
  latitude: number;
  longitude: number;
  state?: string;
  state_hi?: string;
  district?: string;
  district_hi?: string;
  source: DataStatus;
}

export interface RiskContributor {
  factor: string;
  factor_hi: string;
  impact: 'positive' | 'negative';
  impact_hi: string;
  description: string;
  description_hi: string;
  value: number;
}

export interface TrendData {
  years: number[];
  rainfall: number[];
  temperature: number[];
  groundwater: number[];
  risk_score: number[];
}

export interface DataSourceInfo {
  name: string;
  name_hi: string;
  type: string;
  type_hi: string;
  data_period: string;
  status: DataStatus;
  confidence: number;
  description: string;
  description_hi: string;
  url?: string;
  retrieved_at?: string;
}

export interface ConfidenceBreakdown {
  data_completeness: number;
  freshness: number;
  spatial_coverage: number;
  overall: number;
}

export interface Recommendation {
  risk_type: string;
  risk_type_hi: string;
  level: RiskLevel;
  title: string;
  title_hi: string;
  description: string;
  description_hi: string;
  icon: string;
}

export interface ClimateAnalysis {
  id: string;
  location: LocationResult;
  overall_score: number;
  risk_level: RiskLevel;
  risk_level_hi: string;
  flood_risk: number;
  water_stress: number;
  heat_risk: number;
  terrain_risk: number;
  confidence: ConfidenceBreakdown;
  engine: EngineMode;
  data_status: DataStatus;
  contributors: RiskContributor[];
  trends: TrendData;
  recommendations: Recommendation[];
  data_sources: DataSourceInfo[];
  raw_features: Record<string, number | string>;
  ml_predictions?: MLPredictionResult;
  analyzed_at: string;
  disclaimer: string;
  disclaimer_hi: string;
}

export interface ComparisonResult {
  location_a: ClimateAnalysis;
  location_b: ClimateAnalysis;
  comparison: {
    overall_diff: number;
    flood_diff: number;
    water_diff: number;
    heat_diff: number;
    terrain_diff: number;
    lower_risk: 'A' | 'B';
    note: string;
  };
}

export interface HealthStatus {
  status: string;
  version: string;
  mode: string;
  engine: string;
  demo_mode: boolean;
  timestamp: string;
  providers: Record<string, string>;
}
