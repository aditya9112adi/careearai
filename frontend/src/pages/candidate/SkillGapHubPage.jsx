import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { GitCompare, Upload, BookOpen, X, CheckCircle2, AlertTriangle, XCircle } from 'lucide-react';
import { careerAPI, resumeAPI } from '../../services/api';
import { EmptyState, ErrorBanner, GapBadge, PageLoader } from '../../components/common/UI';
import { PageTransition, ScoreRing, SpotlightCard } from '../../components/motion/MotionPrimitives';

export default function SkillGapHubPage() {
  const [resumes, setResumes] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState('');
  const [recs, setRecs] = useState([]);
  const [selectedRecId, setSelectedRecId] = useState('');
  const [clsFilter, setClsFilter] = useState('ALL');
  const [catFilter, setCatFilter] = useState('ALL');
  const [activeSkill, setActiveSkill] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    resumeAPI
      .list()
      .then((res) => {
        setResumes(res.data);
        if (res.data.length > 0) setSelectedResumeId(res.data[0].resume_id);
        else setLoading(false);
      })
      .catch((err) => {
        setError(err.friendlyMessage);
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    if (!selectedResumeId) return;
    setLoading(true);
    careerAPI
      .byResume(selectedResumeId)
      .then((res) => {
        setRecs(res.data);
        if (res.data.length > 0) setSelectedRecId(res.data[0].rec_id);
        else setSelectedRecId('');
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  }, [selectedResumeId]);

  if (loading) return <PageLoader message="Loading interactive skill-gap matrix..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!resumes.length || !recs.length) {
    return (
      <EmptyState
        icon={GitCompare}
        title="No skill-gap analysis available yet"
        description="Upload a resume to inspect Matched, Partially Matched, and Missing competencies across recommended careers."
        action={
          <Link to="/upload" className="btn-primary">
            <Upload className="h-4 w-4" /> Upload Resume
          </Link>
        }
      />
    );
  }

  const activeRec = recs.find((r) => r.rec_id === selectedRecId) || recs[0];
  const gap = activeRec.gap_summary || {};
  const matrix = gap.matrix || [];
  const categories = ['ALL', ...Array.from(new Set(matrix.map((m) => m.category)))];

  const filtered = matrix.filter(
    (m) =>
      (clsFilter === 'ALL' || m.classification === clsFilter) &&
      (catFilter === 'ALL' || m.category === catFilter)
  );

  // Also check which other recommended roles require a clicked skill
  const careersRequiringSkill = (skillName) =>
    recs
      .filter((r) => (r.gap_summary?.matrix || []).some((m) => m.skill_name === skillName))
      .map((r) => r.role_title);

  return (
    <PageTransition className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Interactive Skill-Gap Analysis</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
            Compare your extracted skills against Required & Preferred competencies sorted by PriorityScore.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2.5">
          <select
            className="input w-auto text-xs"
            value={selectedResumeId}
            onChange={(e) => setSelectedResumeId(e.target.value)}
          >
            {resumes.map((r) => (
              <option key={r.resume_id} value={r.resume_id}>
                v{r.version_number} — {r.original_filename}
              </option>
            ))}
          </select>
          <select
            className="input w-auto text-xs font-semibold"
            value={activeRec.rec_id}
            onChange={(e) => setSelectedRecId(e.target.value)}
          >
            {recs.map((r) => (
              <option key={r.rec_id} value={r.rec_id}>
                {r.role_title} ({r.match_percentage}% match)
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Three-State Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <SpotlightCard className="p-5 flex items-center justify-between">
          <div>
            <p className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-zinc-400">Readiness</p>
            <p className="text-xs text-slate-500 dark:text-zinc-400 mt-1">Weighted skill coverage</p>
          </div>
          <ScoreRing score={gap.weighted_readiness_pct || 0} size={76} strokeWidth={7} color="#6366f1" />
        </SpotlightCard>

        <SpotlightCard
          onClick={() => setClsFilter(clsFilter === 'MATCHED' ? 'ALL' : 'MATCHED')}
          className="p-5 cursor-pointer border-emerald-200/70 dark:border-emerald-500/30"
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase text-emerald-700 dark:text-emerald-300">Matched</span>
            <CheckCircle2 className="h-5 w-5 text-emerald-500" />
          </div>
          <p className="text-3xl font-extrabold text-emerald-600 dark:text-emerald-400 mt-2">{gap.matched_count || 0}</p>
          <p className="text-[11px] text-slate-500 dark:text-zinc-400 mt-1">Explicit resume evidence</p>
        </SpotlightCard>

        <SpotlightCard
          onClick={() => setClsFilter(clsFilter === 'PARTIALLY MATCHED' ? 'ALL' : 'PARTIALLY MATCHED')}
          className="p-5 cursor-pointer border-amber-200/70 dark:border-amber-500/30"
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase text-amber-700 dark:text-amber-300">Partially Matched</span>
            <AlertTriangle className="h-5 w-5 text-amber-500" />
          </div>
          <p className="text-3xl font-extrabold text-amber-600 dark:text-amber-400 mt-2">{gap.partial_count || 0}</p>
          <p className="text-[11px] text-slate-500 dark:text-zinc-400 mt-1">Transferable foundation</p>
        </SpotlightCard>

        <SpotlightCard
          onClick={() => setClsFilter(clsFilter === 'MISSING' ? 'ALL' : 'MISSING')}
          className="p-5 cursor-pointer border-rose-200/70 dark:border-rose-500/30"
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase text-rose-700 dark:text-rose-300">Missing</span>
            <XCircle className="h-5 w-5 text-rose-500" />
          </div>
          <p className="text-3xl font-extrabold text-rose-600 dark:text-rose-400 mt-2">{gap.missing_count || 0}</p>
          <p className="text-[11px] text-slate-500 dark:text-zinc-400 mt-1">Priority upskilling targets</p>
        </SpotlightCard>
      </div>

      {/* Filters */}
      <div className="card p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-1.5">
          {['ALL', 'MATCHED', 'PARTIALLY MATCHED', 'MISSING'].map((cls) => (
            <button
              key={cls}
              onClick={() => setClsFilter(cls)}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition ${
                clsFilter === cls
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'bg-slate-100 dark:bg-zinc-800 text-slate-600 dark:text-zinc-300 hover:bg-slate-200 dark:hover:bg-zinc-700'
              }`}
            >
              {cls === 'PARTIALLY MATCHED' ? 'PARTIAL' : cls}
            </button>
          ))}
        </div>

        <select className="input w-auto text-xs" value={catFilter} onChange={(e) => setCatFilter(e.target.value)}>
          {categories.map((cat) => (
            <option key={cat} value={cat}>
              {cat === 'ALL' ? 'All Taxonomy Categories' : cat}
            </option>
          ))}
        </select>
      </div>

      {/* Interactive Skill Grid */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((row) => (
          <SpotlightCard
            key={row.skill_id}
            onClick={() => setActiveSkill(row)}
            className="p-5 cursor-pointer"
          >
            <div className="flex items-start justify-between gap-2 mb-2">
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">{row.skill_name}</h3>
                <p className="text-[11px] text-slate-500 dark:text-zinc-400">{row.category}</p>
              </div>
              <GapBadge classification={row.classification} />
            </div>

            <div className="flex flex-wrap items-center gap-2 mt-3 text-[11px]">
              <span
                className={`badge ${
                  row.req_type === 'REQUIRED'
                    ? 'bg-indigo-50 text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300'
                    : 'bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-300'
                }`}
              >
                {row.req_type}
              </span>
              {row.priority_score > 0 && (
                <span className="badge bg-violet-50 text-violet-700 dark:bg-violet-500/15 dark:text-violet-300">
                  Priority {row.priority_score}
                </span>
              )}
              <span className="text-slate-400 dark:text-zinc-500">Weight {row.priority_weight}</span>
            </div>

            <p className="text-xs text-slate-600 dark:text-zinc-400 mt-3 line-clamp-2">{row.explanation}</p>
          </SpotlightCard>
        ))}
      </div>

      {/* Detail Modal */}
      <AnimatePresence>
        {activeSkill && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setActiveSkill(null)}
            className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-xs flex items-center justify-center p-4"
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.94, y: 14 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.94 }}
              onClick={(e) => e.stopPropagation()}
              className="card max-w-lg w-full p-6 space-y-4"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <GapBadge classification={activeSkill.classification} />
                  <h3 className="text-xl font-bold mt-2">{activeSkill.skill_name}</h3>
                  <p className="text-xs text-slate-500 dark:text-zinc-400">{activeSkill.category}</p>
                </div>
                <button onClick={() => setActiveSkill(null)} className="p-1.5 rounded-lg text-slate-400 hover:bg-slate-100 dark:hover:bg-zinc-800">
                  <X className="h-4 w-4" />
                </button>
              </div>

              <div className="grid grid-cols-3 gap-2.5 text-xs">
                <div className="rounded-xl bg-slate-50 dark:bg-zinc-950 border border-slate-200 dark:border-zinc-800 p-3">
                  <p className="text-slate-400">Type</p>
                  <p className="font-bold mt-0.5">{activeSkill.req_type}</p>
                </div>
                <div className="rounded-xl bg-slate-50 dark:bg-zinc-950 border border-slate-200 dark:border-zinc-800 p-3">
                  <p className="text-slate-400">Market Freq</p>
                  <p className="font-bold mt-0.5">{Math.round((activeSkill.market_freq || 0) * 100)}%</p>
                </div>
                <div className="rounded-xl bg-slate-50 dark:bg-zinc-950 border border-slate-200 dark:border-zinc-800 p-3">
                  <p className="text-slate-400">PriorityScore</p>
                  <p className="font-bold mt-0.5">{activeSkill.priority_score || 0}</p>
                </div>
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-500 dark:text-zinc-400 mb-1">Diagnostic Explanation</p>
                <p className="text-sm text-slate-700 dark:text-zinc-200">{activeSkill.explanation}</p>
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-500 dark:text-zinc-400 mb-1.5">
                  Careers Requiring or Preferring {activeSkill.skill_name}
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {careersRequiringSkill(activeSkill.skill_name).map((title) => (
                    <span key={title} className="badge bg-indigo-50 text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300">
                      {title}
                    </span>
                  ))}
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button onClick={() => setActiveSkill(null)} className="btn-secondary text-xs">
                  Close
                </button>
                <Link to={`/roadmap/${activeRec.rec_id}`} className="btn-primary text-xs">
                  <BookOpen className="h-3.5 w-3.5" /> Open Learning Roadmap
                </Link>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </PageTransition>
  );
}
