"""
ClimaScore Backend — Seed Data
Demo dataset for hackathon prototype.
All values are synthetic sample data for demonstration purposes only.
"""

DEMO_LOCATIONS = [
    {
        "id": "demo-delhi",
        "name": "New Delhi",
        "name_hi": "नई दिल्ली",
        "pin_code": "110001",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "state": "Delhi",
        "state_hi": "दिल्ली",
        "district": "Central Delhi",
        "district_hi": "मध्य दिल्ली"
    },
    {
        "id": "demo-mumbai",
        "name": "Mumbai",
        "name_hi": "मुंबई",
        "pin_code": "400001",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "state": "Maharashtra",
        "state_hi": "महाराष्ट्र",
        "district": "Mumbai City",
        "district_hi": "मुंबई शहर"
    },
    {
        "id": "demo-bengaluru",
        "name": "Bengaluru",
        "name_hi": "बेंगलुरु",
        "pin_code": "560001",
        "latitude": 12.9716,
        "longitude": 77.5946,
        "state": "Karnataka",
        "state_hi": "कर्नाटक",
        "district": "Bangalore Urban",
        "district_hi": "बेंगलुरु शहरी"
    },
    {
        "id": "demo-kanpur",
        "name": "Kanpur",
        "name_hi": "कानपुर",
        "pin_code": "208001",
        "latitude": 26.4499,
        "longitude": 80.3319,
        "state": "Uttar Pradesh",
        "state_hi": "उत्तर प्रदेश",
        "district": "Kanpur Nagar",
        "district_hi": "कानपुर नगर"
    },
    {
        "id": "demo-lucknow",
        "name": "Lucknow",
        "name_hi": "लखनऊ",
        "pin_code": "226001",
        "latitude": 26.8467,
        "longitude": 80.9462,
        "state": "Uttar Pradesh",
        "state_hi": "उत्तर प्रदेश",
        "district": "Lucknow",
        "district_hi": "लखनऊ"
    },
    {
        "id": "demo-jaipur",
        "name": "Jaipur",
        "name_hi": "जयपुर",
        "pin_code": "302001",
        "latitude": 26.9124,
        "longitude": 75.7873,
        "state": "Rajasthan",
        "state_hi": "राजस्थान",
        "district": "Jaipur",
        "district_hi": "जयपुर"
    },
    {
        "id": "demo-chennai",
        "name": "Chennai",
        "name_hi": "चेन्नई",
        "pin_code": "600001",
        "latitude": 13.0827,
        "longitude": 80.2707,
        "state": "Tamil Nadu",
        "state_hi": "तमिल नाडु",
        "district": "Chennai",
        "district_hi": "चेन्नई"
    },
    {
        "id": "demo-kolkata",
        "name": "Kolkata",
        "name_hi": "कोलकाता",
        "pin_code": "700001",
        "latitude": 22.5726,
        "longitude": 88.3639,
        "state": "West Bengal",
        "state_hi": "पश्चिम बंगाल",
        "district": "Kolkata",
        "district_hi": "कोलकाता"
    }
]

# Demo climate data — synthetic sample data for prototype demonstration
# NOT real government data. Clearly labelled as demo/sample.
DEMO_CLIMATE_DATA = {
    "demo-delhi": {
        "flood_risk": 52,
        "water_stress": 71,
        "heat_risk": 82,
        "terrain_risk": 28,
        "annual_rainfall_mm": 797,
        "avg_temperature_c": 25.2,
        "groundwater_level_m": 18.5,
        "groundwater_decline_pct": 12.3,
        "elevation_m": 216,
        "slope_deg": 1.2,
        "distance_to_water_km": 3.8,
        "ndvi": 0.22,
        "urban_density": 0.85,
        "flood_events_5yr": 3,
        "heavy_rain_days_yr": 18,
        "extreme_heat_days_yr": 45,
        "lst_c": 38.5,
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [810, 775, 830, 690, 850, 797],
            "temperature": [24.8, 25.0, 25.1, 25.3, 25.4, 25.2],
            "groundwater": [15.2, 15.8, 16.5, 17.1, 17.8, 18.5],
            "risk_score": [55, 58, 60, 63, 65, 64]
        }
    },
    "demo-mumbai": {
        "flood_risk": 85,
        "water_stress": 45,
        "heat_risk": 68,
        "terrain_risk": 55,
        "annual_rainfall_mm": 2480,
        "avg_temperature_c": 27.1,
        "groundwater_level_m": 8.2,
        "groundwater_decline_pct": 5.1,
        "elevation_m": 14,
        "slope_deg": 2.8,
        "distance_to_water_km": 0.8,
        "ndvi": 0.18,
        "urban_density": 0.92,
        "flood_events_5yr": 8,
        "heavy_rain_days_yr": 42,
        "extreme_heat_days_yr": 22,
        "lst_c": 35.2,
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [2350, 2520, 2680, 2410, 2550, 2480],
            "temperature": [26.8, 26.9, 27.0, 27.1, 27.2, 27.1],
            "groundwater": [6.8, 7.1, 7.4, 7.6, 7.9, 8.2],
            "risk_score": [68, 70, 73, 71, 72, 68]
        }
    },
    "demo-bengaluru": {
        "flood_risk": 42,
        "water_stress": 62,
        "heat_risk": 48,
        "terrain_risk": 22,
        "annual_rainfall_mm": 970,
        "avg_temperature_c": 23.6,
        "groundwater_level_m": 22.4,
        "groundwater_decline_pct": 15.8,
        "elevation_m": 920,
        "slope_deg": 3.5,
        "distance_to_water_km": 5.2,
        "ndvi": 0.32,
        "urban_density": 0.78,
        "flood_events_5yr": 2,
        "heavy_rain_days_yr": 14,
        "extreme_heat_days_yr": 12,
        "lst_c": 32.1,
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [950, 980, 920, 1010, 960, 970],
            "temperature": [23.2, 23.3, 23.4, 23.5, 23.6, 23.6],
            "groundwater": [18.5, 19.2, 20.0, 20.8, 21.6, 22.4],
            "risk_score": [38, 40, 42, 44, 45, 44]
        }
    },
    "demo-kanpur": {
        "flood_risk": 68,
        "water_stress": 74,
        "heat_risk": 81,
        "terrain_risk": 42,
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
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [820, 860, 790, 900, 810, 840],
            "temperature": [25.6, 25.8, 26.0, 26.1, 26.2, 26.1],
            "groundwater": [16.5, 17.4, 18.2, 19.0, 19.9, 20.8],
            "risk_score": [62, 64, 67, 69, 71, 72]
        }
    },
    "demo-lucknow": {
        "flood_risk": 58,
        "water_stress": 65,
        "heat_risk": 76,
        "terrain_risk": 35,
        "annual_rainfall_mm": 920,
        "avg_temperature_c": 25.8,
        "groundwater_level_m": 16.4,
        "groundwater_decline_pct": 10.5,
        "elevation_m": 123,
        "slope_deg": 1.0,
        "distance_to_water_km": 2.1,
        "ndvi": 0.25,
        "urban_density": 0.68,
        "flood_events_5yr": 4,
        "heavy_rain_days_yr": 20,
        "extreme_heat_days_yr": 40,
        "lst_c": 37.8,
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [890, 940, 880, 960, 910, 920],
            "temperature": [25.4, 25.5, 25.6, 25.7, 25.8, 25.8],
            "groundwater": [13.5, 14.1, 14.8, 15.3, 15.8, 16.4],
            "risk_score": [55, 57, 59, 61, 62, 61]
        }
    },
    "demo-jaipur": {
        "flood_risk": 28,
        "water_stress": 88,
        "heat_risk": 85,
        "terrain_risk": 18,
        "annual_rainfall_mm": 520,
        "avg_temperature_c": 25.9,
        "groundwater_level_m": 32.5,
        "groundwater_decline_pct": 22.4,
        "elevation_m": 431,
        "slope_deg": 2.1,
        "distance_to_water_km": 8.5,
        "ndvi": 0.15,
        "urban_density": 0.65,
        "flood_events_5yr": 1,
        "heavy_rain_days_yr": 8,
        "extreme_heat_days_yr": 58,
        "lst_c": 42.1,
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [540, 490, 560, 480, 530, 520],
            "temperature": [25.4, 25.6, 25.7, 25.8, 25.9, 25.9],
            "groundwater": [26.5, 27.8, 29.0, 30.2, 31.4, 32.5],
            "risk_score": [52, 54, 56, 58, 59, 58]
        }
    },
    "demo-chennai": {
        "flood_risk": 78,
        "water_stress": 72,
        "heat_risk": 74,
        "terrain_risk": 48,
        "annual_rainfall_mm": 1400,
        "avg_temperature_c": 28.6,
        "groundwater_level_m": 12.8,
        "groundwater_decline_pct": 14.2,
        "elevation_m": 6,
        "slope_deg": 0.5,
        "distance_to_water_km": 1.5,
        "ndvi": 0.20,
        "urban_density": 0.82,
        "flood_events_5yr": 6,
        "heavy_rain_days_yr": 28,
        "extreme_heat_days_yr": 35,
        "lst_c": 37.2,
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [1350, 1420, 1380, 1500, 1440, 1400],
            "temperature": [28.2, 28.3, 28.4, 28.5, 28.6, 28.6],
            "groundwater": [10.2, 10.8, 11.4, 11.9, 12.4, 12.8],
            "risk_score": [65, 67, 69, 71, 72, 72]
        }
    },
    "demo-kolkata": {
        "flood_risk": 72,
        "water_stress": 38,
        "heat_risk": 65,
        "terrain_risk": 52,
        "annual_rainfall_mm": 1850,
        "avg_temperature_c": 26.8,
        "groundwater_level_m": 6.5,
        "groundwater_decline_pct": 3.8,
        "elevation_m": 9,
        "slope_deg": 0.3,
        "distance_to_water_km": 0.5,
        "ndvi": 0.24,
        "urban_density": 0.88,
        "flood_events_5yr": 7,
        "heavy_rain_days_yr": 35,
        "extreme_heat_days_yr": 28,
        "lst_c": 35.8,
        "trends": {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [1780, 1900, 1820, 1950, 1880, 1850],
            "temperature": [26.4, 26.5, 26.6, 26.7, 26.8, 26.8],
            "groundwater": [5.2, 5.5, 5.8, 6.0, 6.2, 6.5],
            "risk_score": [58, 60, 62, 63, 64, 62]
        }
    }
}

# Data sources metadata
DEMO_DATA_SOURCES = [
    {
        "name": "India Meteorological Department (IMD)",
        "name_hi": "भारतीय मौसम विज्ञान विभाग (IMD)",
        "type": "Official Government Source",
        "type_hi": "आधिकारिक सरकारी स्रोत",
        "data_period": "2019–2024",
        "status": "demo",
        "confidence": 85,
        "description": "Rainfall, temperature, and extreme weather data",
        "description_hi": "वर्षा, तापमान, और चरम मौसम डेटा",
        "url": "https://mausam.imd.gov.in/"
    },
    {
        "name": "Central Ground Water Board (CGWB)",
        "name_hi": "केंद्रीय भूजल बोर्ड (CGWB)",
        "type": "Official Government Source",
        "type_hi": "आधिकारिक सरकारी स्रोत",
        "data_period": "2019–2024",
        "status": "demo",
        "confidence": 82,
        "description": "Groundwater levels, decline trends, and aquifer data",
        "description_hi": "भूजल स्तर, गिरावट प्रवृत्तियाँ, और जलभर डेटा",
        "url": "http://cgwb.gov.in/"
    },
    {
        "name": "OpenStreetMap",
        "name_hi": "ओपनस्ट्रीटमैप",
        "type": "Open Geospatial Source",
        "type_hi": "ओपन भू-स्थानिक स्रोत",
        "data_period": "Current",
        "status": "demo",
        "confidence": 90,
        "description": "Geographic features, water bodies, and terrain data",
        "description_hi": "भौगोलिक विशेषताएँ, जल निकाय, और भूभाग डेटा",
        "url": "https://www.openstreetmap.org/"
    },
    {
        "name": "Public Elevation Dataset",
        "name_hi": "सार्वजनिक ऊँचाई डेटासेट",
        "type": "Public Environmental Source",
        "type_hi": "सार्वजनिक पर्यावरण स्रोत",
        "data_period": "2020–2024",
        "status": "demo",
        "confidence": 88,
        "description": "Elevation, slope, and terrain classification",
        "description_hi": "ऊँचाई, ढलान, और भूभाग वर्गीकरण",
        "url": ""
    },
    {
        "name": "Satellite Environmental Data",
        "name_hi": "उपग्रह पर्यावरण डेटा",
        "type": "Public Environmental Source",
        "type_hi": "सार्वजनिक पर्यावरण स्रोत",
        "data_period": "2019–2024",
        "status": "demo",
        "confidence": 80,
        "description": "Land surface temperature, vegetation index, and urban density",
        "description_hi": "भूमि सतह तापमान, वनस्पति सूचकांक, और शहरी घनत्व",
        "url": ""
    }
]
