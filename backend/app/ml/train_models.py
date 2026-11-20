"""
ClimaScore — ML Model Training Script
Trains and serializes all models:
- XGBoost, Random Forest, Gradient Boosting, AdaBoost, Bagging, Voting, and Stacking Regressors
- Logistic Regression, Gradient Boosting, AdaBoost, Bagging, and Stacking Classifiers
- Dimension-specific Flood, Water Stress, Heat, and Terrain Regressors
- LSTM Climate Time-Series Forecaster
- Feature scalers, label encoders, and model registry metadata.

Usage:
    py -m app.ml.train_models
"""

from .train_all_models import (
    train_and_evaluate_all,
    generate_training_data,
    FEATURE_NAMES,
    RISK_CATEGORIES,
    MODEL_DIR
)

# Alias for backward compatibility with research_engine
generate_synthetic_dataset = generate_training_data


def train_all():
    """Main entrypoint for model training pipeline."""
    return train_and_evaluate_all()


if __name__ == "__main__":
    train_all()
