// ClimaScore — API Client
// Handles all communication with the backend

import type { ClimateAnalysis, LocationResult, ComparisonResult, HealthStatus } from './types';

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  try {
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });
    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }
    return response.json();
  } catch (error) {
    console.warn(`API call failed for ${endpoint}:`, error);
    throw error;
  }
}

export async function getHealth(): Promise<HealthStatus> {
  return fetchAPI<HealthStatus>('/health');
}

export async function searchLocations(query: string, type: string = 'auto'): Promise<{ results: LocationResult[]; count: number }> {
  return fetchAPI(`/locations/search?q=${encodeURIComponent(query)}&type=${type}`);
}

export async function getDemoLocations(): Promise<{ locations: LocationResult[]; count: number }> {
  return fetchAPI('/locations/demo');
}

export async function analyzeClimate(latitude: number, longitude: number, locationName?: string, pinCode?: string): Promise<ClimateAnalysis> {
  return fetchAPI<ClimateAnalysis>('/climate/analyze', {
    method: 'POST',
    body: JSON.stringify({
      latitude,
      longitude,
      location_name: locationName,
      pin_code: pinCode,
    }),
  });
}

export async function getReport(analysisId: string): Promise<ClimateAnalysis> {
  return fetchAPI<ClimateAnalysis>(`/climate/report/${analysisId}`);
}

export async function getDataSources(): Promise<{ sources: any[]; mode: string; note: string }> {
  return fetchAPI('/climate/sources');
}

export async function getTrend(locationId: string): Promise<any> {
  return fetchAPI(`/climate/trend/${locationId}`);
}

export async function compareLocations(
  locationA: { latitude: number; longitude: number; location_name?: string },
  locationB: { latitude: number; longitude: number; location_name?: string }
): Promise<ComparisonResult> {
  return fetchAPI<ComparisonResult>('/compare', {
    method: 'POST',
    body: JSON.stringify({
      location_a: locationA,
      location_b: locationB,
    }),
  });
}
