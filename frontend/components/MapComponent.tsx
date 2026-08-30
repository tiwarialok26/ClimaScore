'use client';

import React, { useEffect, useRef, useState } from 'react';
import type { LocationResult, ClimateAnalysis } from '@/lib/types';
import { getRiskColor, getRiskLabel } from '@/lib/utils';
import { Layers, Navigation, RefreshCw } from 'lucide-react';

interface MapProps {
  center?: [number, number];
  zoom?: number;
  locations?: LocationResult[];
  selectedLocation?: LocationResult | null;
  onLocationSelect?: (lat: number, lng: number) => void;
  analysis?: ClimateAnalysis | null;
  lang?: 'en' | 'hi';
}

const DEFAULT_SCORES: Record<string, number> = {
  'demo-kanpur': 69,
  'demo-mumbai': 68,
  'demo-delhi': 64,
  'demo-jaipur': 58,
  'demo-chennai': 72,
  'demo-kolkata': 62,
  'demo-lucknow': 61,
  'demo-bengaluru': 44,
};

export default function MapComponent({
  center = [22.5937, 78.9629],
  zoom = 5,
  locations = [],
  selectedLocation,
  onLocationSelect,
  analysis,
  lang = 'en',
}: MapProps) {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<any>(null);
  const markersRef = useRef<any[]>([]);
  const riskCircleRef = useRef<any>(null);
  const gridLayersRef = useRef<any[]>([]);

  const [showRiskLayer, setShowRiskLayer] = useState(true);

  // Initialize map
  useEffect(() => {
    if (!mapContainerRef.current) return;

    let isMounted = true;

    import('leaflet').then((L) => {
      if (!isMounted || !mapContainerRef.current) return;

      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }

      const map = L.map(mapContainerRef.current, {
        center: center,
        zoom: zoom,
        zoomControl: true,
        attributionControl: true,
      });

      mapInstanceRef.current = map;

      // Pure OpenStreetMap standard tiles — 100% Free, NO API KEY, NO WATERMARK
      const tileUrl = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';
      L.tileLayer(tileUrl, {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        subdomains: ['a', 'b', 'c'],
        maxZoom: 19,
      }).addTo(map);

      map.on('click', (e: any) => {
        if (onLocationSelect) {
          onLocationSelect(e.latlng.lat, e.latlng.lng);
        }
      });

      renderMarkers(L, map);
    });

    return () => {
      isMounted = false;
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, []);

  // Update center & zoom when prop changes
  useEffect(() => {
    if (mapInstanceRef.current && center) {
      mapInstanceRef.current.setView(center, zoom, { animate: true });
    }
  }, [center[0], center[1], zoom]);

  // Render markers and layers
  const renderMarkers = (L: any, map: any) => {
    markersRef.current.forEach((m) => m.remove());
    markersRef.current = [];

    if (riskCircleRef.current) {
      riskCircleRef.current.remove();
      riskCircleRef.current = null;
    }

    gridLayersRef.current.forEach((l) => l.remove());
    gridLayersRef.current = [];

    // Draw risk catchment zones around locations if enabled
    if (showRiskLayer) {
      locations.forEach((loc) => {
        const score = DEFAULT_SCORES[loc.id] || 50;
        const color = getRiskColor(score);

        const circle = L.circle([loc.latitude, loc.longitude], {
          color: color,
          fillColor: color,
          fillOpacity: 0.12,
          weight: 2,
          radius: 12000, // 12km buffer zone
          dashArray: '5, 8',
        }).addTo(map);

        gridLayersRef.current.push(circle);
      });
    }

    // Add markers for all locations
    locations.forEach((loc) => {
      const isSelected = selectedLocation?.id === loc.id;
      const score = isSelected && analysis ? analysis.overall_score : (DEFAULT_SCORES[loc.id] || 50);
      const riskColor = getRiskColor(score);

      const customHtml = `
        <div style="
          position: relative;
          display: flex;
          align-items: center;
          justify-content: center;
          width: ${isSelected ? '38px' : '30px'};
          height: ${isSelected ? '38px' : '30px'};
          background-color: ${riskColor};
          border: 3px solid #ffffff;
          border-radius: 50%;
          box-shadow: 0 4px 12px rgba(0,0,0,0.3);
          cursor: pointer;
        ">
          <div style="
            width: 10px;
            height: 10px;
            background-color: #ffffff;
            border-radius: 50%;
          "></div>
          ${
            isSelected
              ? `<div style="
                  position: absolute;
                  width: 56px;
                  height: 56px;
                  border-radius: 50%;
                  border: 2px solid ${riskColor};
                  opacity: 0.6;
                  animation: ping 2s cubic-bezier(0, 0, 0.2, 1) infinite;
                "></div>`
              : ''
          }
        </div>
      `;

      const icon = L.divIcon({
        html: customHtml,
        className: 'custom-map-pin',
        iconSize: [isSelected ? 38 : 30, isSelected ? 38 : 30],
        iconAnchor: [isSelected ? 19 : 15, isSelected ? 19 : 15],
      });

      const marker = L.marker([loc.latitude, loc.longitude], { icon }).addTo(map);

      // Large, clear, readable popup font sizes
      const popupContent = `
        <div style="font-family: 'Inter', system-ui, sans-serif; min-width: 260px; padding: 6px;">
          <div style="display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 8px;">
            <strong style="font-size: 16px; color: #0f172a;">${lang === 'hi' && loc.name_hi ? loc.name_hi : loc.name}</strong>
            <span style="font-size: 13px; font-weight: 700; padding: 3px 8px; border-radius: 9999px; background: #f1f5f9; color: #334155;">
              PIN: ${loc.pin_code || 'N/A'}
            </span>
          </div>
          <div style="font-size: 13px; color: #64748b; margin-bottom: 10px;">
            Lat: ${loc.latitude.toFixed(4)}°N, Lon: ${loc.longitude.toFixed(4)}°E
          </div>
          ${
            isSelected && analysis
              ? `
            <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px; margin-bottom: 6px;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <span style="font-size: 14px; font-weight: 600; color: #1e293b;">Overall Risk Score:</span>
                <span style="font-size: 18px; font-weight: 800; color: ${getRiskColor(analysis.overall_score)};">
                  ${analysis.overall_score} / 100
                </span>
              </div>
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 13px; color: #334155;">
                <div style="background: #ffffff; padding: 5px 8px; border-radius: 6px; border: 1px solid #f1f5f9;">🌊 Flood: <b style="color: ${getRiskColor(analysis.flood_risk)}">${analysis.flood_risk}</b></div>
                <div style="background: #ffffff; padding: 5px 8px; border-radius: 6px; border: 1px solid #f1f5f9;">💧 Water: <b style="color: ${getRiskColor(analysis.water_stress)}">${analysis.water_stress}</b></div>
                <div style="background: #ffffff; padding: 5px 8px; border-radius: 6px; border: 1px solid #f1f5f9;">🌡️ Heat: <b style="color: ${getRiskColor(analysis.heat_risk)}">${analysis.heat_risk}</b></div>
                <div style="background: #ffffff; padding: 5px 8px; border-radius: 6px; border: 1px solid #f1f5f9;">⛰️ Terrain: <b style="color: ${getRiskColor(analysis.terrain_risk)}">${analysis.terrain_risk}</b></div>
              </div>
            </div>
            `
              : `
            <div style="font-size: 13px; color: #475569; padding: 4px 0;">
              Click marker or select from list to inspect full risk telemetry.
            </div>
            `
          }
        </div>
      `;

      marker.bindPopup(popupContent);
      marker.on('click', () => {
        if (onLocationSelect) {
          onLocationSelect(loc.latitude, loc.longitude);
        }
      });

      markersRef.current.push(marker);

      if (isSelected) {
        marker.openPopup();
      }
    });

    // Immediate 3km high-precision impact circle for selected location
    if (selectedLocation) {
      const riskScore = analysis?.overall_score || (DEFAULT_SCORES[selectedLocation.id] || 50);
      const riskColor = getRiskColor(riskScore);

      const immediateCircle = L.circle([selectedLocation.latitude, selectedLocation.longitude], {
        color: riskColor,
        fillColor: riskColor,
        fillOpacity: 0.22,
        weight: 2.5,
        radius: 3000, // 3km immediate assessment radius
      }).addTo(map);

      riskCircleRef.current = immediateCircle;
    }
  };

  useEffect(() => {
    if (mapInstanceRef.current) {
      import('leaflet').then((L) => {
        if (mapInstanceRef.current) {
          renderMarkers(L, mapInstanceRef.current);
        }
      });
    }
  }, [locations, selectedLocation, analysis, showRiskLayer, lang]);

  const handleCenterOnSelected = () => {
    if (mapInstanceRef.current && selectedLocation) {
      mapInstanceRef.current.setView([selectedLocation.latitude, selectedLocation.longitude], 13, {
        animate: true,
      });
    } else if (mapInstanceRef.current) {
      mapInstanceRef.current.setView([22.5937, 78.9629], 5, { animate: true });
    }
  };

  const handleResetMap = () => {
    if (mapInstanceRef.current) {
      mapInstanceRef.current.setView([22.5937, 78.9629], 5, { animate: true });
    }
  };

  return (
    <div className="relative w-full h-[520px] bg-slate-100 overflow-hidden select-none">
      {/* Map DOM Element */}
      <div ref={mapContainerRef} className="w-full h-full z-0" />

      {/* Floating Map Controls Toolbar */}
      <div className="absolute top-4 right-4 z-10 flex flex-col gap-2.5">
        <button
          onClick={handleCenterOnSelected}
          title={lang === 'hi' ? 'स्थान पर केंद्रित करें' : 'Center on location'}
          className="bg-white hover:bg-slate-50 text-slate-800 px-3.5 py-2.5 rounded-xl shadow-md border border-slate-200 text-sm font-semibold flex items-center gap-2 transition-all hover:scale-105"
        >
          <Navigation size={16} className="text-slate-800" />
          <span>
            {lang === 'hi' ? 'केंद्रित करें' : 'Center'}
          </span>
        </button>

        <button
          onClick={() => setShowRiskLayer((prev) => !prev)}
          title={lang === 'hi' ? 'जोखिम परत टॉगल करें' : 'Toggle risk zone overlay'}
          className={`px-3.5 py-2.5 rounded-xl shadow-md border text-sm font-semibold flex items-center gap-2 transition-all hover:scale-105 ${
            showRiskLayer
              ? 'bg-slate-900 text-white border-slate-900'
              : 'bg-white text-slate-800 border-slate-200 hover:bg-slate-50'
          }`}
        >
          <Layers size={16} />
          <span>
            {lang === 'hi' ? 'जोखिम परत' : 'Risk Layer'}
          </span>
        </button>

        <button
          onClick={handleResetMap}
          title={lang === 'hi' ? 'मानचित्र रीसेट करें' : 'Reset view to all India'}
          className="bg-white hover:bg-slate-50 text-slate-800 px-3.5 py-2.5 rounded-xl shadow-md border border-slate-200 text-sm font-semibold flex items-center gap-2 transition-all hover:scale-105"
        >
          <RefreshCw size={16} />
          <span>
            {lang === 'hi' ? 'रीसेट' : 'Reset'}
          </span>
        </button>
      </div>

      {/* Map Legend Overlay with large readable fonts */}
      <div className="absolute bottom-5 left-5 z-10 bg-white/95 backdrop-blur-md border border-slate-200 rounded-2xl p-4 shadow-xl max-w-[280px]">
        <div className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-2.5 flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-slate-900"></span>
          {lang === 'hi' ? 'जलवायु जोखिम पैमाना' : 'Climate Risk Scale'}
        </div>
        <div className="grid grid-cols-2 gap-x-4 gap-y-2 text-xs">
          <div className="flex items-center gap-2">
            <span className="w-3.5 h-3.5 rounded-full bg-emerald-500 flex-shrink-0 shadow-sm" />
            <span className="text-slate-700 font-semibold">0–25 {lang === 'hi' ? 'कम' : 'Low'}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-3.5 h-3.5 rounded-full bg-amber-500 flex-shrink-0 shadow-sm" />
            <span className="text-slate-700 font-semibold">26–50 {lang === 'hi' ? 'मध्यम' : 'Moderate'}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-3.5 h-3.5 rounded-full bg-orange-500 flex-shrink-0 shadow-sm" />
            <span className="text-slate-700 font-semibold">51–75 {lang === 'hi' ? 'उच्च' : 'High'}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-3.5 h-3.5 rounded-full bg-red-500 flex-shrink-0 shadow-sm" />
            <span className="text-slate-700 font-semibold">76–100 {lang === 'hi' ? 'अति उच्च' : 'Very High'}</span>
          </div>
        </div>
        <div className="mt-3 pt-2.5 border-t border-slate-100 text-xs text-slate-500">
          3km direct radius + 12km catchment zone
        </div>
      </div>
    </div>
  );
}
