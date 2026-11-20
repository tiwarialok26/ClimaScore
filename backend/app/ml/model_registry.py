"""
ClimaScore — ML Model Registry & Governance Framework
Maintains metadata, validation status, versioning, performance tiers,
and production champion selection for all trained climate risk models.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import joblib

logger = logging.getLogger(__name__)

REGISTRY_FILE = os.path.join(os.path.dirname(__file__), "models", "model_registry.json")


class ModelRegistry:
    """
    Central governance registry for ClimaScore models.
    Tracks production champions, candidate models, metrics, and feature schemas.
    """

    def __init__(self, registry_path: str = REGISTRY_FILE):
        self.registry_path = registry_path
        self._registry_data: Dict[str, Any] = {
            "version": "2.0.0",
            "last_updated": datetime.now().isoformat(),
            "active_champions": {
                "overall_regression": "stacking_ensemble",
                "risk_classification": "gradient_boosting_classifier",
                "flood_regression": "gradient_boosting_flood",
                "water_stress_regression": "gradient_boosting_water",
                "heat_regression": "gradient_boosting_heat",
                "terrain_regression": "gradient_boosting_terrain",
                "timeseries_forecaster": "lstm_climate_forecaster",
            },
            "models": {}
        }
        self.load()

    def load(self):
        """Load registry from disk if available."""
        if os.path.exists(self.registry_path):
            try:
                with open(self.registry_path, "r", encoding="utf-8") as f:
                    self._registry_data = json.load(f)
            except Exception as e:
                logger.warning(f"Could not read model registry JSON: {e}")

    def save(self):
        """Persist registry to disk."""
        os.makedirs(os.path.dirname(self.registry_path), exist_ok=True)
        self._registry_data["last_updated"] = datetime.now().isoformat()
        with open(self.registry_path, "w", encoding="utf-8") as f:
            json.dump(self._registry_data, f, indent=2)

    def register_model(
        self,
        model_id: str,
        name: str,
        version: str,
        task: str,
        architecture: str,
        dataset_version: str,
        features: List[str],
        metrics: Dict[str, Any],
        preprocessing_config: Dict[str, Any],
        validation_status: str = "validated",
        is_champion: bool = False
    ):
        """Register or update a model record."""
        entry = {
            "model_id": model_id,
            "name": name,
            "version": version,
            "task": task,
            "architecture": architecture,
            "dataset_version": dataset_version,
            "registered_at": datetime.now().isoformat(),
            "selected_features": features,
            "metrics": metrics,
            "preprocessing": preprocessing_config,
            "validation_status": validation_status,
            "is_champion": is_champion
        }
        self._registry_data["models"][model_id] = entry
        if is_champion:
            target_key = f"{task}_champion" if not task.endswith("champion") else task
            self._registry_data["active_champions"][target_key] = model_id
        self.save()

    def get_champion(self, task_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve current production champion model for a task."""
        model_id = self._registry_data.get("active_champions", {}).get(task_key)
        if model_id and model_id in self._registry_data.get("models", {}):
            return self._registry_data["models"][model_id]
        return None

    def list_models(self) -> List[Dict[str, Any]]:
        """Return all registered model entries."""
        return list(self._registry_data.get("models", {}).values())

    def get_summary(self) -> Dict[str, Any]:
        """Summary overview for API response."""
        return {
            "registry_version": self._registry_data.get("version", "2.0.0"),
            "last_updated": self._registry_data.get("last_updated"),
            "total_registered_models": len(self._registry_data.get("models", {})),
            "active_champions": self._registry_data.get("active_champions", {}),
            "models": self._registry_data.get("models", {})
        }


# Singleton
_registry_instance: Optional[ModelRegistry] = None


def get_model_registry() -> ModelRegistry:
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = ModelRegistry()
    return _registry_instance
