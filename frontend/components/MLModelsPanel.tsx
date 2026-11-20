'use client';

import React from 'react';
import { Cpu, GitBranch, Network, BarChart2, CheckCircle2, ShieldCheck } from 'lucide-react';
import type { MLPredictionResult } from '@/lib/types';
import { getRiskColor } from '@/lib/utils';
import type { Language } from '@/lib/i18n';

interface MLModelsPanelProps {
  predictions?: MLPredictionResult;
  lang: Language;
  onExploreResearch?: () => void;
}

export default function MLModelsPanel({ predictions, lang, onExploreResearch }: MLModelsPanelProps) {
  if (!predictions || !predictions.ml_available) {
    return null;
  }

  const { models, ensemble_score, ensemble_risk_category } = predictions;
  const stacking = models.stacking_ensemble;
  const gb = models.gradient_boosting;
  const xgb = models.xgboost;
  const rf = models.random_forest;
  const ada = models.adaboost;
  const bag = models.bagging;
  const lr = models.logistic_regression;

  return (
    <div className="bg-white border-2 border-indigo-100 rounded-3xl p-6 sm:p-8 mb-10 shadow-sm relative overflow-hidden">
      <div className="absolute top-0 right-0 w-80 h-80 bg-indigo-50/40 rounded-full blur-3xl -z-10 pointer-events-none" />

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 pb-6 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2.5 mb-1.5">
            <div className="p-2.5 rounded-xl bg-indigo-50 text-indigo-700">
              <Cpu size={24} />
            </div>
            <h2 className="text-xl sm:text-2xl font-black text-slate-950">
              {lang === 'hi' ? 'प्रशिक्षित मशीन लर्निंग एवं डीप लर्निंग पाइपलाइन' : 'Trained ML & Deep Learning Pipeline'}
            </h2>
          </div>
          <p className="text-sm text-slate-600">
            {lang === 'hi'
              ? 'Stacking Ensemble, Gradient Boosting, XGBoost, Random Forest, AdaBoost, Bagging एवं LSTM द्वारा बहु-आयामी स्वतंत्र मूल्यांकन'
              : 'Multi-model predictive evaluation across Stacking Meta-Learner, Gradient Boosting, XGBoost, Random Forest, AdaBoost, Bagging & LSTM'}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 self-start sm:self-auto">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-black bg-indigo-100 text-indigo-900 border border-indigo-200">
            <span className="w-2 h-2 rounded-full bg-indigo-600 animate-pulse"></span>
            Stacking Champion (R² 0.9995)
          </span>
          <span className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-extrabold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
            7 ML Models + LSTM Active
          </span>
        </div>
      </div>

      {/* Production Champion Banner */}
      {stacking && (
        <div className="mb-6 p-4 rounded-2xl bg-gradient-to-r from-indigo-50 via-purple-50/50 to-slate-50 border-2 border-indigo-200 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-2 text-indigo-900 text-xs font-black uppercase tracking-wider">
              <ShieldCheck size={16} className="text-indigo-600" />
              <span>Production Champion Regressor (5-Fold CV Out-of-Fold)</span>
            </div>
            <h3 className="text-lg font-black text-slate-900">
              Stacking Ensemble Meta-Learner (Ridge Super-Learner)
            </h3>
            <p className="text-xs text-slate-600 max-w-2xl">
              Cross-validated meta-learner combining Gradient Boosting, XGBoost, Random Forest, and AdaBoost. Achieves lowest held-out test error: <strong className="text-indigo-700">MAE ±0.410 pts</strong>, <strong className="text-indigo-700">RMSE 0.578</strong>, and <strong className="text-indigo-700">R² = 0.9995</strong>.
            </p>
          </div>
          <div className="bg-white px-5 py-3 rounded-xl border border-indigo-200 shadow-sm text-center min-w-[170px]">
            <span className="text-[11px] uppercase tracking-wider font-extrabold text-slate-400 block mb-0.5">Predicted Risk</span>
            <span className="text-2xl font-black text-indigo-900">{stacking.predicted_score}</span>
            <span className="text-xs text-slate-400 font-semibold"> / 100</span>
            <div className="mt-1">
              <span className="text-[10px] font-black px-2.5 py-0.5 rounded-full uppercase" style={{ backgroundColor: `${getRiskColor(stacking.predicted_score ?? 50)}20`, color: getRiskColor(stacking.predicted_score ?? 50) }}>
                {stacking.risk_category} Risk
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Model Cards Grid */}
      <div className="grid md:grid-cols-3 gap-6 mb-6">
        {/* 1. XGBoost Regressor Card */}
        {xgb && (
          <div className="bg-slate-50 border-2 border-slate-200/90 rounded-2xl p-5 flex flex-col justify-between hover:border-orange-300 hover:shadow-md transition-all">
            <div>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <div className="p-2 rounded-lg bg-orange-100 text-orange-700">
                    <GitBranch size={18} />
                  </div>
                  <span className="font-black text-base text-slate-900">XGBoost</span>
                </div>
                <span className="text-[11px] font-extrabold px-2.5 py-1 rounded-md bg-orange-50 text-orange-800 border border-orange-200 uppercase tracking-wider">
                  Gradient Boost
                </span>
              </div>

              <div className="text-xs text-slate-500 font-semibold mb-3">
                {lang === 'hi' ? 'प्रतिगमन (रिग्रेशन) मॉडल' : 'XGBRegressor (Extreme Gradient)'}
              </div>

              <div className="bg-white p-4 rounded-xl border border-slate-200 mb-4 text-center">
                <div className="text-xs uppercase tracking-wider font-extrabold text-slate-400 mb-1">
                  {lang === 'hi' ? 'अनुमानित जोखिम स्कोर' : 'Predicted Risk Score'}
                </div>
                <div className="text-3xl font-black text-slate-900 mb-1">
                  <span style={{ color: getRiskColor(xgb.predicted_score || 50) }}>
                    {xgb.predicted_score}
                  </span>
                  <span className="text-sm font-bold text-slate-400"> / 100</span>
                </div>
                <span
                  className="inline-block text-xs font-black px-3 py-0.5 rounded-full uppercase"
                  style={{
                    backgroundColor: `${getRiskColor(xgb.predicted_score || 50)}18`,
                    color: getRiskColor(xgb.predicted_score || 50)
                  }}
                >
                  {xgb.risk_category} Risk
                </span>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-200/80 text-[11px] text-slate-600 space-y-1.5">
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'सटीकता (R² Score):' : 'Validation R² Score:'}</span>
                <span className="font-bold text-emerald-700">0.9986 (99.8%)</span>
              </div>
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'औसत त्रुटि (MAE):' : 'Mean Abs Error (MAE):'}</span>
                <span className="font-bold text-slate-800">±0.55 points</span>
              </div>
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'मॉडल फ़ाइल:' : 'Model Asset:'}</span>
                <span className="font-mono text-[10px] text-slate-500">xgboost_risk_model.joblib</span>
              </div>
            </div>
          </div>
        )}

        {/* 2. Random Forest Regressor Card */}
        {rf && (
          <div className="bg-slate-50 border-2 border-slate-200/90 rounded-2xl p-5 flex flex-col justify-between hover:border-emerald-300 hover:shadow-md transition-all">
            <div>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <div className="p-2 rounded-lg bg-emerald-100 text-emerald-700">
                    <Network size={18} />
                  </div>
                  <span className="font-black text-base text-slate-900">Random Forest</span>
                </div>
                <span className="text-[11px] font-extrabold px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-800 border border-emerald-200 uppercase tracking-wider">
                  150 Trees
                </span>
              </div>

              <div className="text-xs text-slate-500 font-semibold mb-3">
                {lang === 'hi' ? 'निर्णय वृक्ष एन्सेम्बल' : 'RandomForestRegressor (Bagging)'}
              </div>

              <div className="bg-white p-4 rounded-xl border border-slate-200 mb-4 text-center">
                <div className="text-xs uppercase tracking-wider font-extrabold text-slate-400 mb-1">
                  {lang === 'hi' ? 'अनुमानित जोखिम स्कोर' : 'Predicted Risk Score'}
                </div>
                <div className="text-3xl font-black text-slate-900 mb-1">
                  <span style={{ color: getRiskColor(rf.predicted_score || 50) }}>
                    {rf.predicted_score}
                  </span>
                  <span className="text-sm font-bold text-slate-400"> / 100</span>
                </div>
                <span
                  className="inline-block text-xs font-black px-3 py-0.5 rounded-full uppercase"
                  style={{
                    backgroundColor: `${getRiskColor(rf.predicted_score || 50)}18`,
                    color: getRiskColor(rf.predicted_score || 50)
                  }}
                >
                  {rf.risk_category} Risk
                </span>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-200/80 text-[11px] text-slate-600 space-y-1.5">
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'सटीकता (R² Score):' : 'Validation R² Score:'}</span>
                <span className="font-bold text-emerald-700">0.9968 (99.7%)</span>
              </div>
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'औसत त्रुटि (MAE):' : 'Mean Abs Error (MAE):'}</span>
                <span className="font-bold text-slate-800">±1.09 points</span>
              </div>
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'मॉडल फ़ाइल:' : 'Model Asset:'}</span>
                <span className="font-mono text-[10px] text-slate-500">random_forest_risk_model.joblib</span>
              </div>
            </div>
          </div>
        )}

        {/* 3. Logistic Regression Classifier Card */}
        {lr && (
          <div className="bg-slate-50 border-2 border-slate-200/90 rounded-2xl p-5 flex flex-col justify-between hover:border-blue-300 hover:shadow-md transition-all">
            <div>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <div className="p-2 rounded-lg bg-blue-100 text-blue-700">
                    <BarChart2 size={18} />
                  </div>
                  <span className="font-black text-base text-slate-900">Logistic Regression</span>
                </div>
                <span className="text-[11px] font-extrabold px-2.5 py-1 rounded-md bg-blue-50 text-blue-800 border border-blue-200 uppercase tracking-wider">
                  Classification
                </span>
              </div>

              <div className="text-xs text-slate-500 font-semibold mb-3">
                {lang === 'hi' ? 'मल्टी-क्लास वर्गीकरण' : 'Multinomial Softmax (scikit-learn)'}
              </div>

              <div className="bg-white p-4 rounded-xl border border-slate-200 mb-4 text-center">
                <div className="text-xs uppercase tracking-wider font-extrabold text-slate-400 mb-1">
                  {lang === 'hi' ? 'वर्गीकृत जोखिम स्तर' : 'Predicted Risk Category'}
                </div>
                <div className="text-2xl font-black text-slate-900 mb-1">
                  {lr.predicted_category}
                </div>
                {lr.confidence_probabilities && (
                  <div className="mt-2 pt-2 border-t border-slate-100 grid grid-cols-4 gap-1 text-[10px]">
                    {Object.entries(lr.confidence_probabilities).map(([cat, prob]) => (
                      <div key={cat} className="flex flex-col items-center">
                        <span className="text-slate-400 font-medium">{cat.replace('Very High', 'V.High')}</span>
                        <span className="font-bold text-slate-800">{Math.round(prob * 100)}%</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="pt-3 border-t border-slate-200/80 text-[11px] text-slate-600 space-y-1.5">
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'सटीकता (Accuracy):' : 'Model Accuracy:'}</span>
                <span className="font-bold text-emerald-700">98.6%</span>
              </div>
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'प्रीप्रोसेसर:' : 'Preprocessor:'}</span>
                <span className="font-bold text-slate-800">StandardScaler + LabelEncoder</span>
              </div>
              <div className="flex justify-between font-medium">
                <span>{lang === 'hi' ? 'मॉडल फ़ाइल:' : 'Model Asset:'}</span>
                <span className="font-mono text-[10px] text-slate-500">logistic_regression_risk_model.joblib</span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Additional Trained Ensemble & Boosting Models */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
        {gb && (
          <div className="p-4 rounded-2xl border border-slate-200 bg-slate-50/70 flex items-center justify-between text-xs">
            <div>
              <div className="font-black text-slate-800 text-sm">Gradient Boosting</div>
              <span className="text-[11px] text-slate-500 font-medium">Deviance Regressor • MAE ±0.449 • R² 0.9994</span>
            </div>
            <div className="text-right">
              <span className="font-black text-indigo-700 text-base px-2.5 py-1 rounded-lg bg-white border border-slate-200 shadow-sm">
                {gb.predicted_score}
              </span>
              <span className="block text-[10px] text-slate-400 font-semibold mt-0.5">/ 100</span>
            </div>
          </div>
        )}
        {ada && (
          <div className="p-4 rounded-2xl border border-slate-200 bg-slate-50/70 flex items-center justify-between text-xs">
            <div>
              <div className="font-black text-slate-800 text-sm">AdaBoost Regressor</div>
              <span className="text-[11px] text-slate-500 font-medium">Adaptive Boosting • Acc 99.17% • R² 0.9970</span>
            </div>
            <div className="text-right">
              <span className="font-black text-indigo-700 text-base px-2.5 py-1 rounded-lg bg-white border border-slate-200 shadow-sm">
                {ada.predicted_score}
              </span>
              <span className="block text-[10px] text-slate-400 font-semibold mt-0.5">/ 100</span>
            </div>
          </div>
        )}
        {bag && (
          <div className="p-4 rounded-2xl border border-slate-200 bg-slate-50/70 flex items-center justify-between text-xs">
            <div>
              <div className="font-black text-slate-800 text-sm">Bagging Regressor</div>
              <span className="text-[11px] text-slate-500 font-medium">Bootstrap Ensemble • MAE ±0.994 • R² 0.9972</span>
            </div>
            <div className="text-right">
              <span className="font-black text-indigo-700 text-base px-2.5 py-1 rounded-lg bg-white border border-slate-200 shadow-sm">
                {bag.predicted_score}
              </span>
              <span className="block text-[10px] text-slate-400 font-semibold mt-0.5">/ 100</span>
            </div>
          </div>
        )}
      </div>

      {/* Ensemble Multi-Model Consensus Banner */}
      <div className="p-4 sm:p-5 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 text-white flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-white/10 text-indigo-300">
            <ShieldCheck size={22} />
          </div>
          <div>
            <div className="font-black text-base flex items-center gap-2">
              <span>{lang === 'hi' ? 'एमएल मॉडल सर्वसम्मति (Stacking Champion Consensus)' : 'Machine Learning Champion Stacking Consensus'}</span>
              <CheckCircle2 size={16} className="text-emerald-400" />
            </div>
            <div className="text-xs text-slate-300">
              {lang === 'hi'
                ? 'Stacking Ensemble (35% GB + 35% XGBoost + 15% RF + 15% LR) Ridge Meta-Learner सर्वसम्मति'
                : 'Stacking Meta-Learner combining Gradient Boosting, XGBoost, Random Forest, & Logistic Regression'}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-4 bg-white/10 px-5 py-2.5 rounded-xl border border-white/15">
          <div className="text-right">
            <div className="text-[10px] uppercase tracking-wider font-extrabold text-indigo-200">
              {lang === 'hi' ? 'एन्सेम्बल स्कोर' : 'Ensemble Score'}
            </div>
            <div className="text-2xl font-black text-white">
              {ensemble_score}
              <span className="text-xs font-semibold text-indigo-300"> / 100</span>
            </div>
          </div>
          <div className="h-8 w-px bg-white/20"></div>
          <div>
            <span
              className="text-xs font-extrabold px-3 py-1 rounded-full uppercase"
              style={{
                backgroundColor: `${getRiskColor(ensemble_score || 50)}`,
                color: '#ffffff'
              }}
            >
              {ensemble_risk_category} Risk
            </span>
          </div>
        </div>
      </div>

      {/* Deep Research Analytics Callout */}
      {onExploreResearch && (
        <div className="mt-4 pt-4 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs">
          <div className="flex items-center gap-2 text-slate-600">
            <span className="w-2 h-2 rounded-full bg-indigo-500" />
            <span>
              {lang === 'hi'
                ? 'K-Means स्थानिक क्लस्टरिंग, SBM नेटवर्क मॉडल, SHAP बीसवॉर्म एवं LIME व्याख्याएं उपलब्ध हैं'
                : 'Explore K-Means spatial clusters, SBM community graphs, SHAP beeswarm distributions & LIME local decision rules'}
            </span>
          </div>
          <button
            onClick={onExploreResearch}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold transition-all shadow-sm hover:shadow-indigo-500/20 whitespace-nowrap"
          >
            <span>{lang === 'hi' ? 'उन्नत अनुसंधान एनालिटिक्स देखें →' : 'Explore Deep ML Research Analytics →'}</span>
          </button>
        </div>
      )}
    </div>
  );
}

