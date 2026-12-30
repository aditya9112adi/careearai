import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowLeft, BookOpen, Sparkles, CheckCircle2, AlertCircle, X } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Cell,
  ReferenceLine,
  CartesianGrid,
} from 'recharts';
import { careerAPI } from '../../services/api';
import { ErrorBanner, GapBadge, PageLoader } from '../../components/common/UI';
import { PageTransition, ScoreRing } from '../../components/motion/MotionPrimitives';

export default function CareerDetailPage() {
  const { recId } = useParams();
  const [rec, setRec] = useState(null);
  const [reqFilter, setReqFilter] = useState('ALL');
  const [clsFilter, setClsFilter] = useState('ALL');
  const [selectedSkill, setSelectedSkill] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    setLoading(true);
    careerAPI
      .detail(recId)
      .then((res) => setRec(res.data))
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  }, [recId]);

  if (loading) return <PageLoader message="Loading skill-gap & explainability report..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!rec) return null;

  const gap = rec.gap_summary || {};
  const xai = rec.xai_reasons || {};
  const matrix = (gap.matrix || []).filter(
    (row) =>
      (reqFilter === 'ALL' || row.req_type === reqFilter) &&
      (clsFilter === 'ALL' || row.classification === clsFilter)
  );
  const contributions = (xai.feature_contributions || []).slice(0, 10);

  return (
    <PageTransition className="space-y-6">
      <Link
        to="/recommendations"
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 dark:text-zinc-400 hover:text-indigo-600 dark:hover:text-indigo-400"
      >
        <ArrowLeft className="h-3.5 w-3.5" /> Back to Career Recommendations
      </Link>

      {/* Hero summary */}
      <div className="card p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
        <div className="max-w-2xl">
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <span className="badge bg-indigo-50 text-indigo-700 border border-indigo-200 dark:bg-indigo-500/15 dark:text-indigo-300 dark:border-indigo-500/30">
              {rec.domain}
            </span>
            <span className="badge bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
              {rec.experience_level}
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">{rec.role_title}</h1>
          <p className="text-sm text-slate-600 dark:text-zinc-400 mt-2 leading-relaxed">{rec.role_description}</p>
        </div>

        <div className="flex flex-wrap items-center gap-5 shrink-0">
          <ScoreRing score={rec.match_percentage} size={98} strokeWidth={8} label="Semantic" color="#6366f1" />
          <ScoreRing score={gap.weighted_readiness_pct || 0} size={98} strokeWidth={8} label="Readiness" color="#10b981" />
          <Link to={`/roadmap/${rec.rec_id}`} className="btn-primary py-3 px-5">
            <BookOpen className="h-4 w-4" /> Open Roadmap
          </Link>
        </div>
      </div>

      {/* Explainable AI + Feature Contribution */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="card p-6 lg:col-span-6 space-y-4">
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-indigo-500" />
            <h2 className="text-base font-bold">Why This Career Was Recommended</h2>
          </div>
          <p className="text-xs text-slate-500 dark:text-zinc-400 bg-slate-50 dark:bg-zinc-950/60 border border-slate-200/80 dark:border-zinc-800 rounded-xl p-3">
            {xai.model_note}
          </p>
          <ul className="space-y-2.5">
            {(xai.positive_reasons || []).map((reason, idx) => (
              <li key={idx} className="flex items-start gap-2.5 text-sm text-slate-700 dark:text-zinc-300">
                <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <span>{reason}</span>
              </li>
            ))}
          </ul>

          {(xai.improvement_areas || []).length > 0 && (
            <div className="pt-4 border-t border-slate-100 dark:border-zinc-800">
              <h3 className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-zinc-400 mb-2.5">
                Highest-Impact Improvement Areas
              </h3>
              <div className="space-y-2">
                {xai.improvement_areas.slice(0, 5).map((area) => (
                  <div
                    key={area.skill_name}
                    className="flex items-center justify-between text-xs bg-rose-50/70 dark:bg-rose-500/10 border border-rose-100 dark:border-rose-500/20 rounded-xl px-3.5 py-2.5"
                  >
                    <span className="flex items-center gap-2 font-medium text-rose-900 dark:text-rose-200">
                      <AlertCircle className="h-3.5 w-3.5 text-rose-500" />
                      {area.skill_name}{' '}
                      <span className="text-[10px] text-rose-600 dark:text-rose-400">({area.req_type})</span>
                    </span>
                    <span className="font-bold text-emerald-600 dark:text-emerald-400">
                      +{area.estimated_readiness_gain_pct}% readiness
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="card p-6 lg:col-span-6">
          <h2 className="text-base font-bold">Skill Weight Attribution</h2>
          <p className="text-xs text-slate-500 dark:text-zinc-400 mt-0.5 mb-4">
            Positive bars boost readiness; negative bars represent missing weighted competencies.
          </p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={contributions} layout="vertical" margin={{ left: 24, right: 16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis type="number" tick={{ fontSize: 11, fill: '#94a3b8' }} unit="%" />
                <YAxis type="category" dataKey="feature" width={115} tick={{ fontSize: 11, fill: '#94a3b8' }} />
                <Tooltip
                  formatter={(val) => `${val}%`}
                  contentStyle={{
                    backgroundColor: '#18181b',
                    border: '1px solid #27272a',
                    borderRadius: '12px',
                    color: '#f4f4f5',
                    fontSize: '12px',
                  }}
                />
                <ReferenceLine x={0} stroke="#64748b" />
                <Bar dataKey="impact_pct" radius={[0, 5, 5, 0]}>
                  {contributions.map((entry, idx) => (
                    <Cell
                      key={idx}
                      fill={
                        entry.status === 'MATCHED'
                          ? '#10b981'
                          : entry.status === 'PARTIALLY MATCHED'
                          ? '#f59e0b'
                          : '#f43f5e'
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* SHAP & LIME Perturbation Attributions + Baseline Scores */}
      {(xai.shap_attributions?.length > 0 || xai.lime_surrogate?.length > 0 || Object.keys(xai.baseline_scores || {}).length > 0) && (
        <div className="grid lg:grid-cols-3 gap-5">
          <div className="card p-5 space-y-3">
            <h3 className="text-sm font-bold">Leave-One-Out Perturbation (SHAP-style)</h3>
            <p className="text-[11px] text-slate-500 dark:text-zinc-400">
              Marginal cosine shift f(C) − f(C \ skill) when removing each skill from your profile vector:
            </p>
            <div className="space-y-1.5">
              {(xai.shap_attributions || []).slice(0, 6).map((item) => (
                <div key={item.skill_name} className="flex items-center justify-between text-xs py-1 border-b border-slate-100 dark:border-zinc-800/70">
                  <span className="font-medium">{item.skill_name}</span>
                  <span className={`font-bold ${item.marginal_delta_pct >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-500'}`}>
                    {item.marginal_delta_pct > 0 ? `+${item.marginal_delta_pct}%` : `${item.marginal_delta_pct}%`}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="card p-5 space-y-3">
            <h3 className="text-sm font-bold">LIME Local Surrogate Weights</h3>
            <p className="text-[11px] text-slate-500 dark:text-zinc-400">
              Weighted ridge coefficients over sparse local skill perturbations:
            </p>
            <div className="space-y-1.5">
              {(xai.lime_surrogate || []).slice(0, 6).map((item) => (
                <div key={item.skill_name} className="flex items-center justify-between text-xs py-1 border-b border-slate-100 dark:border-zinc-800/70">
                  <span className="font-medium">{item.skill_name}</span>
                  <span className={`font-bold ${item.lime_weight_pct >= 0 ? 'text-indigo-600 dark:text-indigo-400' : 'text-amber-500'}`}>
                    {item.lime_weight_pct > 0 ? `+${item.lime_weight_pct}%` : `${item.lime_weight_pct}%`}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="card p-5 space-y-3">
            <h3 className="text-sm font-bold">Paradigm Comparison for Role</h3>
            <p className="text-[11px] text-slate-500 dark:text-zinc-400">
              Side-by-side comparison against classical lexical baselines:
            </p>
            <div className="space-y-2 pt-1">
              {[
                ['Semantic Match', xai.baseline_scores?.semantic_pct ?? rec.match_percentage, 'bg-indigo-600'],
                ['TF-IDF Cosine', xai.baseline_scores?.tfidf_cosine_pct ?? 0, 'bg-sky-500'],
                ['Okapi BM25', xai.baseline_scores?.bm25_normalized_pct ?? 0, 'bg-amber-500'],
                ['Keyword Overlap', xai.baseline_scores?.keyword_overlap_pct ?? 0, 'bg-emerald-500'],
              ].map(([label, val, barColor]) => (
                <div key={label} className="space-y-1 text-xs">
                  <div className="flex justify-between">
                    <span className="text-slate-600 dark:text-zinc-300">{label}</span>
                    <span className="font-bold">{val}%</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-slate-100 dark:bg-zinc-800 overflow-hidden">
                    <div className={`h-full rounded-full ${barColor}`} style={{ width: `${Math.min(100, val)}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Interactive Skill Matrix */}
      <div className="card p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h2 className="text-base font-bold">Interactive Skill-Gap Matrix</h2>
            <p className="text-xs text-slate-500 dark:text-zinc-400">
              Click any skill card to inspect why it matters and its priority weight.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <div className="flex items-center gap-1 bg-slate-100 dark:bg-zinc-800/80 p-1 rounded-xl">
              {['ALL', 'REQUIRED', 'PREFERRED'].map((tab) => (
                <button
                  key={tab}
                  onClick={() => setReqFilter(tab)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold transition ${
                    reqFilter === tab
                      ? 'bg-white dark:bg-zinc-950 text-slate-900 dark:text-white shadow-sm'
                      : 'text-slate-500 dark:text-zinc-400'
                  }`}
                >
                  {tab}
                </button>
              ))}
            </div>
            <div className="flex items-center gap-1 bg-slate-100 dark:bg-zinc-800/80 p-1 rounded-xl">
              {['ALL', 'MATCHED', 'PARTIALLY MATCHED', 'MISSING'].map((cls) => (
                <button
                  key={cls}
                  onClick={() => setClsFilter(cls)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold transition ${
                    clsFilter === cls
                      ? 'bg-white dark:bg-zinc-950 text-slate-900 dark:text-white shadow-sm'
                      : 'text-slate-500 dark:text-zinc-400'
                  }`}
                >
                  {cls === 'PARTIALLY MATCHED' ? 'PARTIAL' : cls}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {matrix.map((row) => (
            <motion.button
              key={row.skill_id}
              whileHover={{ y: -2 }}
              onClick={() => setSelectedSkill(row)}
              className="text-left rounded-2xl border border-slate-200/80 dark:border-zinc-800 bg-slate-50/70 dark:bg-zinc-950/50 p-4 hover:border-indigo-400/60 transition"
            >
              <div className="flex items-start justify-between gap-2 mb-2">
                <span className="font-bold text-sm text-slate-900 dark:text-white">{row.skill_name}</span>
                <GapBadge classification={row.classification} />
              </div>
              <div className="flex items-center gap-2 text-[11px] text-slate-500 dark:text-zinc-400">
                <span>{row.req_type}</span>
                <span>•</span>
                <span>Weight {row.priority_weight}</span>
              </div>
              <p className="text-xs text-slate-600 dark:text-zinc-400 mt-2 line-clamp-2">{row.explanation}</p>
            </motion.button>
          ))}
        </div>
      </div>

      {/* Interactive Skill Detail Modal */}
      <AnimatePresence>
        {selectedSkill && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-xs flex items-center justify-center p-4"
            onClick={() => setSelectedSkill(null)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.94, y: 12 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.94 }}
              onClick={(e) => e.stopPropagation()}
              className="card max-w-md w-full p-6 space-y-4"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <GapBadge classification={selectedSkill.classification} />
                  <h3 className="text-xl font-bold mt-2">{selectedSkill.skill_name}</h3>
                  <p className="text-xs text-slate-500 dark:text-zinc-400">{selectedSkill.category}</p>
                </div>
                <button
                  onClick={() => setSelectedSkill(null)}
                  className="p-1.5 rounded-lg text-slate-400 hover:bg-slate-100 dark:hover:bg-zinc-800"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="rounded-xl bg-slate-50 dark:bg-zinc-950 border border-slate-200 dark:border-zinc-800 p-3">
                  <p className="text-slate-400">Requirement</p>
                  <p className="font-bold mt-0.5">{selectedSkill.req_type}</p>
                </div>
                <div className="rounded-xl bg-slate-50 dark:bg-zinc-950 border border-slate-200 dark:border-zinc-800 p-3">
                  <p className="text-slate-400">Priority Weight</p>
                  <p className="font-bold mt-0.5">{selectedSkill.priority_weight}</p>
                </div>
              </div>
              <p className="text-sm text-slate-600 dark:text-zinc-300 leading-relaxed">
                {selectedSkill.explanation}
              </p>
              <div className="flex justify-end gap-2 pt-2">
                <button onClick={() => setSelectedSkill(null)} className="btn-secondary text-xs">
                  Close
                </button>
                {selectedSkill.classification !== 'MATCHED' && (
                  <Link to={`/roadmap/${rec.rec_id}`} className="btn-primary text-xs">
                    <BookOpen className="h-3.5 w-3.5" /> View Learning Resources
                  </Link>
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </PageTransition>
  );
}
