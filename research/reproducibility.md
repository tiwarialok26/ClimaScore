# ClimaScore Reproducibility Guide

Instructions for reproducing all data ingestion pipelines, model training benchmarks, and server deployments.

---

## 1. System Requirements & Environment Setup

- **Python Version:** Python 3.10+ (Tested on Python 3.12)
- **Node.js Version:** Node.js 18+ (Tested with Next.js 16.3 Turbopack)
- **OS:** Windows / Linux / macOS

### Installation:
```bash
# Clone the repository
git clone https://github.com/tiwarialok26/ClimaScore.git
cd ClimaScore

# Python Virtual Environment
py -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# Install Backend Dependencies
pip install -r backend/requirements.txt

# Install Frontend Dependencies
cd frontend
npm install
cd ..
```

---

## 2. Reproduce Model Training & Evaluation

To re-run the entire model training, calibration, and validation pipeline:
```bash
# Run comprehensive training pipeline
py -m backend.app.ml.train_all_models
```
This script will:
1. Generate the standard reproducible dataset ($N = 6,000$, seed = 42).
2. Train all 8 regressors and 5 classifiers.
3. Compute 5-fold cross-validation out-of-fold predictions for Stacking.
4. Train the LSTM recurrent forecaster across 35 epochs.
5. Save model artifacts to `backend/app/ml/models/`.
6. Output serialized `training_metadata.joblib`.

---

## 3. Verify Real Data Endpoints

To test live API connectivity and feature generation:
```bash
# Start backend
cd backend
py -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Query real data features for New Delhi:
curl "http://localhost:8000/api/data/real-features?lat=28.6139&lon=77.209"

# Query dataset provenance:
curl "http://localhost:8000/api/data/provenance"

# Run full automated test suite:
py -m pytest backend/tests -v
```

---

## 4. Frontend Execution
```bash
cd frontend
npm run dev
# Open http://localhost:3000 in your browser
```
