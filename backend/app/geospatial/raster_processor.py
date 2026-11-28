"""
ClimaScore — Geospatial Raster Processor
Computes terrain slope, aspect, elevation profiles, and micro-topography
from DEM elevation matrices or point samples.
"""
import math
from typing import List, Tuple, Dict, Any, Optional
import numpy as np


class RasterProcessor:
    """
    Processes digital elevation models (DEM) to derive slope, aspect, and terrain roughness.
    """

    @staticmethod
    def calculate_slope_and_aspect(
        elevation_grid_3x3: List[List[float]],
        cell_size_m: float = 30.0
    ) -> Dict[str, float]:
        """
        Calculate slope in degrees and aspect using Horn's 3x3 algorithm (Horn, 1981).
        Grid order:
        [ [z_nw, z_n, z_ne],
          [z_w,  z_c, z_e ],
          [z_sw, z_s, z_se] ]
        """
        grid = np.array(elevation_grid_3x3, dtype=float)
        if grid.shape != (3, 3):
            return {"slope_deg": 2.0, "aspect_deg": 0.0, "roughness_m": 0.0}

        # Horn's weighting
        dz_dx = ((grid[0, 2] + 2 * grid[1, 2] + grid[2, 2]) -
                 (grid[0, 0] + 2 * grid[1, 0] + grid[2, 0])) / (8 * cell_size_m)
        dz_dy = ((grid[2, 0] + 2 * grid[2, 1] + grid[2, 2]) -
                 (grid[0, 0] + 2 * grid[0, 1] + grid[0, 2])) / (8 * cell_size_m)

        slope_rad = math.atan(math.sqrt(dz_dx**2 + dz_dy**2))
        slope_deg = math.degrees(slope_rad)

        aspect_rad = math.atan2(dz_dy, -dz_dx)
        aspect_deg = math.degrees(aspect_rad)
        if aspect_deg < 0:
            aspect_deg += 360.0

        roughness = float(np.std(grid))

        return {
            "slope_deg": round(slope_deg, 2),
            "aspect_deg": round(aspect_deg, 1),
            "roughness_m": round(roughness, 2)
        }

    @staticmethod
    def estimate_topographic_wetness_index(slope_deg: float, catchment_area_m2: float = 1000.0) -> float:
        """
        Topographic Wetness Index (TWI = ln(a / tan(beta)))
        Indicates accumulation of water and flood pooling potential.
        """
        beta_rad = math.radians(max(0.1, slope_deg))
        tan_beta = math.tan(beta_rad)
        twi = math.log(max(1.0, catchment_area_m2) / max(0.001, tan_beta))
        return round(float(twi), 2)
