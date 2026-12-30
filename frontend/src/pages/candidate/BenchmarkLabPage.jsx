import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BarChart3, ShieldCheck, Upload, CheckCircle2, Lock } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import { careerAPI, resumeAPI } from '../../services/api';
import { EmptyState, ErrorBanner, PageLoader, StatCard } from '../../components/common/UI';
import { PageTransition } from '../../components/motion/MotionPrimitives';

export default function BenchmarkLabPage() {
  const [resumes, setResumes] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    resumeAPI
      .list()
      .then((res) => {
        setResumes(res.data);
        if (res.data.length > 0) setSelectedId(res.data[0].resume_id);
        else setLoading(false);
      })
      .catch((err) => {
        setError(err.friendlyMessage);
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    setLoading(true);
    careerAPI
      .benchmark(selectedId)
      .then((res) => setData(res.data))
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  }, [selectedId]);

  if (loading) return <PageLoader message="Running comparative retrieval & PII invariance benchmark..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!resumes.length || !data) {
    return (
      <EmptyState
        icon={BarChart3}
        title="No resume to benchmark"
        description="Upload a resume to run side-by-side Semantic vs Keyword Overlap vs TF-IDF vs Okapi BM25 comparisons and PII invariance verification."
        action={
          <Link to="/upload" className="btn-primary">
            <Upload className="h-4 w-4" /> Upload Resume
          </Link>
        }
      />
    );
  }

  const { rows, summary, pii_invariance_check, pii_audit } = data;
  const topChart = rows.slice(0, 7).map((r) => ({
    role: r.role_title.length > 14 ? `${r.role_title.slice(0, 14)}…` : r.role_title,
    Semantic: r.semantic_score,
    TFIDF: r.tfidf_cosine,
    BM25: r.bm25_normalized,
    Keyword: r.keyword_overlap,
  }));

  return (
    <PageTransition className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">AI Benchmark & Fairness Lab</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
            Live ablation comparing Semantic Matching against Keyword Overlap, TF-IDF, and Okapi BM25 + PII Zero-Drift Audit.
          </p>
        </div>
        <select
          className="input w-auto text-xs"
          value={selectedId}
          onChange={(e) => setSelectedId(e.target.value)}
        >
          {resumes.map((r) => (
            <option key={r.resume_id} value={r.resume_id}>
              v{r.version_number} — {r.original_filename}
            </option>
          ))}
        </select>
      </div>

      {/* Summary KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Avg Semantic" numericValue={summary.avg_semantic} decimals={1} suffix="%" subtitle="Primary Dense Engine" icon={BarChart3} accent="indigo" />
        <StatCard label="Avg TF-IDF" numericValue={summary.avg_tfidf} decimals={1} suffix="%" subtitle="Lexical Baseline" icon={BarChart3} accent="sky" />
        <StatCard label="Avg Okapi BM25" numericValue={summary.avg_bm25} decimals={1} suffix="%" subtitle="k1=1.5, b=0.75" icon={BarChart3} accent="amber" />
        <StatCard label="Avg Keyword Overlap" numericValue={summary.avg_keyword} decimals={1} suffix="%" subtitle="Exact Token Baseline" icon={BarChart3} accent="emerald" />
      </div>

      {/* Counterfactual PII Invariance Verification (TC-09) */}
      <div className="card p-6 border-emerald-200/80 dark:border-emerald-500/30 bg-emerald-50/40 dark:bg-emerald-500/5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <div className="h-10 w-10 rounded-xl bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shrink-0">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold flex items-center gap-2">
                Counterfactual PII Invariance Audit (TC-09)
                <span className="badge bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-300">
                  <CheckCircle2 className="h-3 w-3 mr-1" />
                  {pii_invariance_check.passed ? 'PASSED' : 'CHECK'}
                </span>
              </h2>
              <p className="text-xs text-slate-600 dark:text-zinc-400 mt-1">
                {pii_invariance_check.verdict} Max score drift across {pii_invariance_check.roles_checked} roles:{' '}
                <b>{pii_invariance_check.max_score_drift}</b>.
              </p>
            </div>
          </div>
          <div className="flex flex-wrap gap-2 text-[11px]">
            <span className="badge bg-white dark:bg-zinc-900 border border-slate-200 dark:border-zinc-800">
              <Lock className="h-3 w-3 mr-1 text-indigo-500" />
              Emails masked: {pii_audit.emails_redacted || 0}
            </span>
            <span className="badge bg-white dark:bg-zinc-900 border border-slate-200 dark:border-zinc-800">
              Phones masked: {pii_audit.phones_redacted || 0}
            </span>
            <span className="badge bg-white dark:bg-zinc-900 border border-slate-200 dark:border-zinc-800">
              Names masked: {pii_audit.names_redacted || 0}
            </span>
          </div>
        </div>
      </div>

      {/* Multi-paradigm Chart */}
      <div className="card p-6">
        <h2 className="text-base font-bold mb-1">Comparative Score Distribution (Top 7 Roles)</h2>
        <p className="text-xs text-slate-500 dark:text-zinc-400 mb-4">
          Comparing Primary Semantic Match against Keyword Overlap, TF-IDF Cosine, and Okapi BM25.
        </p>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={topChart}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
              <XAxis dataKey="role" tick={{ fontSize: 11, fill: '#94a3b8' }} />
              <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} unit="%" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#18181b',
                  border: '1px solid #27272a',
                  borderRadius: '12px',
                  color: '#f4f4f5',
                  fontSize: '12px',
                }}
              />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Bar dataKey="Semantic" fill="#6366f1" radius={[4, 4, 0, 0]} />
              <Bar dataKey="TFIDF" fill="#0ea5e9" radius={[4, 4, 0, 0]} />
              <Bar dataKey="BM25" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Keyword" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Full Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-zinc-950/60 border-b border-slate-200 dark:border-zinc-800 text-xs uppercase text-slate-500 dark:text-zinc-400">
              <tr>
                <th className="px-5 py-3">Role Title</th>
                <th className="px-5 py-3">Domain</th>
                <th className="px-5 py-3">Semantic</th>
                <th className="px-5 py-3">TF-IDF</th>
                <th className="px-5 py-3">Okapi BM25</th>
                <th className="px-5 py-3">Keyword Overlap</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
              {rows.map((r) => (
                <tr key={r.role_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40">
                  <td className="px-5 py-3 font-semibold">{r.role_title}</td>
                  <td className="px-5 py-3 text-xs text-slate-500 dark:text-zinc-400">{r.domain}</td>
                  <td className="px-5 py-3 font-bold text-indigo-600 dark:text-indigo-400">{r.semantic_score}%</td>
                  <td className="px-5 py-3">{r.tfidf_cosine}%</td>
                  <td className="px-5 py-3">{r.bm25_normalized}%</td>
                  <td className="px-5 py-3">{r.keyword_overlap}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </PageTransition>
  );
}
