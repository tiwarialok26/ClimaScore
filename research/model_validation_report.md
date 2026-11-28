# ClimaScore Model Validation & Benchmark Report

Empirical comparison of Baseline Physical Equations, Individual ML Models, Advanced Ensembles, and Deep Learning Time-Series Forecasters on an untouched test set of $N = 1,200$ samples.

---

## 1. Multi-Class Risk Classification Performance ($N = 1,200$)

Classes: **High (287), Low (339), Moderate (274), Very High (300)**

| Model Algorithm | Accuracy | Macro Precision | Macro Recall | Macro $F_1$ Score | Weighted $F_1$ Score | Validation Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **AdaBoost Classifier** | **99.17%** | **0.9912** | **0.9924** | **0.9917** | **0.9917** | Evaluated |
| **Gradient Boosting Classifier** | **99.08%** | **0.9903** | **0.9917** | **0.9909** | **0.9908** | **Production Champion** |
| **Bagging Classifier (100 Trees)**| **99.08%** | **0.9903** | **0.9917** | **0.9909** | **0.9908** | Evaluated |
| **Stacking Classifier** | **99.08%** | **0.9903** | **0.9917** | **0.9909** | **0.9908** | Meta-Ensemble |
| **Logistic Regression (Multinomial)**| **99.08%** | **0.9903** | **0.9917** | **0.9909** | **0.9908** | Linear Baseline |

### Confusion Matrix (AdaBoost Classifier):
$$\begin{pmatrix} 
287 & 0 & 0 & 0 \\
0 & 331 & 8 & 0 \\
0 & 0 & 274 & 0 \\
2 & 0 & 0 & 298 
\end{pmatrix}$$

---

## 2. Continuous ClimaScore Regression Models (0–100 Scale, $N = 1,200$)

Target variable: `overall_score` (0–100 continuous composite).

| Model Algorithm | Mean Absolute Error (MAE) | Root Mean Squared Error (RMSE) | Coefficient of Determination ($R^2$) | Production Role |
| :--- | :---: | :---: | :---: | :---: |
| **Stacking Ensemble (RidgeCV Meta)** | **0.4102** | **0.5779** | **0.9995** | **Production Champion (Lowest Error)** |
| **Gradient Boosting Regressor** | **0.4493** | **0.6626** | **0.9994** | Top Single Model |
| **XGBoost Regressor** | **0.4578** | **0.6803** | **0.9994** | Base Learner |
| **Voting Ensemble (Weighted)** | **0.5595** | **0.8344** | **0.9991** | Ensemble Consensus |
| **Random Forest Regressor** | **0.8280** | **1.2857** | **0.9977** | Bagging Baseline |
| **Bagging Regressor (100 Trees)** | **0.9943** | **1.4354** | **0.9972** | Variance Reduction Model |
| **AdaBoost Regressor** | **1.0114** | **1.4925** | **0.9970** | Boosting Model |

---

## 3. Deep Learning Recurrent Climate Forecaster (LSTM-RNN)

- **Architecture:** Multivariate Recurrent Neural Network with 24 LSTM units, Tanh/Sigmoid gates, Dense projection.
- **Sequential Context:** $T = 3$ years historical sliding window.
- **Overall $R^2$:** **0.9752 (97.52%)**
- **Rainfall Forecast MAE:** $57.13\text{ mm}$ (RMSE: $72.91\text{ mm}$)
- **Temperature Forecast MAE:** $0.76^\circ\text{C}$ (RMSE: $0.91^\circ\text{C}$)
- **Groundwater Forecast MAE:** $1.31\text{ m}$ (RMSE: $1.62\text{ m}$)
- **Validation Loss:** $0.0434$ at Early Stopping Epoch 35.

---

## 4. Explainable AI (SHAP & LIME) Alignment

- **Global Feature Importance (SHAP):**
  1. `annual_rainfall_mm` (Mean $|SHAP| = 14.2$)
  2. `groundwater_level_m` (Mean $|SHAP| = 11.8$)
  3. `avg_temperature_c` (Mean $|SHAP| = 10.5$)
  4. `flood_events_5yr` (Mean $|SHAP| = 8.9$)
  5. `elevation_m` (Mean $|SHAP| = 6.4$)
- Feature attribution directly reflects physical hydrological and meteorological mechanics, confirming that the ML models learn genuine environmental relationships rather than spurious artifacts.
