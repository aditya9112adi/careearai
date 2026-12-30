import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Compass, Bookmark, BookOpen, RefreshCw, GitCompare, Upload } from 'lucide-react';
import { bookmarkAPI, careerAPI, resumeAPI } from '../../services/api';
import { EmptyState, ErrorBanner, PageLoader } from '../../components/common/UI';
import { PageTransition, ScoreRing, StaggerGrid, StaggerItem } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function RecommendationsPage() {
  const { addToast } = useToast();
  const [resumes, setResumes] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState('');
  const [recs, setRecs] = useState([]);
  const [domainFilter, setDomainFilter] = useState('');
  const [minScore, setMinScore] = useState(0);
  const [compareIds, setCompareIds] = useState([]);
  const [bookmarkedRoles, setBookmarkedRoles] = useState(new Set());
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([resumeAPI.list(), bookmarkAPI.list()])
      .then(([rRes, bRes]) => {
        setResumes(rRes.data);
        setBookmarkedRoles(new Set((bRes.data.roles || []).map((r) => r.role_id)));
        if (rRes.data.length > 0) setSelectedResumeId(rRes.data[0].resume_id);
        else setLoading(false);
      })
      .catch((err) => {
        setError(err.friendlyMessage);
        setLoading(false);
      });
  }, []);

  const loadRecs = (rid) => {
    if (!rid) return;
    setLoading(true);
    careerAPI
      .byResume(rid)
      .then((res) => setRecs(res.data))
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (selectedResumeId) loadRecs(selectedResumeId);
  }, [selectedResumeId]);

  const handleRerun = async () => {
    if (!selectedResumeId) return;
    setRunning(true);
    try {
      const res = await careerAPI.recommend({ resume_id: selectedResumeId, top_k: 12 });
      setRecs(res.data);
      addToast('Semantic career recommendations refreshed!', 'success');
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    } finally {
      setRunning(false);
    }
  };

  const toggleBookmark = async (roleId) => {
    try {
      const res = await bookmarkAPI.toggle('ROLE', roleId);
      setBookmarkedRoles((prev) => {
        const next = new Set(prev);
        if (res.data.bookmarked) next.add(roleId);
        else next.delete(roleId);
        return next;
      });
      addToast(res.data.bookmarked ? 'Role bookmarked.' : 'Bookmark removed.', 'info');
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  const toggleCompare = (roleId) => {
    setCompareIds((prev) => {
      if (prev.includes(roleId)) return prev.filter((id) => id !== roleId);
      if (prev.length >= 3) {
        addToast('Select up to 3 roles to compare.', 'info');
        return prev;
      }
      return [...prev, roleId];
    });
  };

  if (loading) return <PageLoader message="Finding semantic career matches..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!resumes.length) {
    return (
      <EmptyState
        icon={Compass}
        title="No resume uploaded yet"
        description="Upload a resume to generate AI-powered semantic career recommendations."
        action={
          <Link to="/upload" className="btn-primary">
            <Upload className="h-4 w-4" /> Upload Resume
          </Link>
        }
      />
    );
  }

  const domains = Array.from(new Set(recs.map((r) => r.domain)));
  const filtered = recs.filter(
    (r) => (!domainFilter || r.domain === domainFilter) && r.match_percentage >= minScore
  );
  const compared = recs.filter((r) => compareIds.includes(r.role_id));

  return (
    <PageTransition className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Career Recommendations</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
            Ranked by <b>Semantic Match Score</b> (cosine similarity — not hiring probability).
          </p>
        </div>
        <button disabled={running} onClick={handleRerun} className="btn-primary text-xs">
          <RefreshCw className={`h-4 w-4 ${running ? 'animate-spin' : ''}`} />
          Re-run Matching
        </button>
      </div>

      {/* Filters */}
      <div className="card p-4 flex flex-wrap items-center gap-4">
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
          className="input w-auto text-xs"
          value={domainFilter}
          onChange={(e) => setDomainFilter(e.target.value)}
        >
          <option value="">All Domains</option>
          {domains.map((d) => (
            <option key={d} value={d}>
              {d}
            </option>
          ))}
        </select>

        <div className="flex items-center gap-2 text-xs text-slate-600 dark:text-zinc-400">
          <span>Min Match: {minScore}%</span>
          <input
            type="range"
            min="0"
            max="80"
            step="5"
            value={minScore}
            onChange={(e) => setMinScore(Number(e.target.value))}
            className="accent-indigo-600"
          />
        </div>
      </div>

      {/* Comparison Tray */}
      {compared.length >= 2 && (
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          className="card p-5 border-indigo-200 dark:border-indigo-500/40 bg-indigo-50/40 dark:bg-indigo-500/10"
        >
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-indigo-900 dark:text-indigo-200 flex items-center gap-2">
              <GitCompare className="h-4 w-4" /> Role Comparison ({compared.length})
            </h2>
            <button onClick={() => setCompareIds([])} className="text-xs text-indigo-600 dark:text-indigo-300 font-semibold">
              Clear
            </button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="text-slate-500 dark:text-zinc-400 border-b border-indigo-200/50 dark:border-indigo-500/20">
                  <th className="py-2 pr-4">Metric</th>
                  {compared.map((r) => (
                    <th key={r.role_id} className="py-2 pr-4 font-bold">{r.role_title}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-indigo-200/40 dark:divide-indigo-500/15">
                <tr>
                  <td className="py-2 pr-4 text-slate-600 dark:text-zinc-400">Semantic Match</td>
                  {compared.map((r) => (
                    <td key={r.role_id} className="py-2 pr-4 font-bold text-indigo-600 dark:text-indigo-300">{r.match_percentage}%</td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2 pr-4 text-slate-600 dark:text-zinc-400">Skill Readiness</td>
                  {compared.map((r) => (
                    <td key={r.role_id} className="py-2 pr-4 font-semibold">{r.gap_summary.weighted_readiness_pct}%</td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2 pr-4 text-slate-600 dark:text-zinc-400">Matched / Partial / Missing</td>
                  {compared.map((r) => (
                    <td key={r.role_id} className="py-2 pr-4">
                      {r.gap_summary.matched_count} / {r.gap_summary.partial_count} / {r.gap_summary.missing_count}
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2 pr-4 text-slate-600 dark:text-zinc-400">Top Missing Skills</td>
                  {compared.map((r) => (
                    <td key={r.role_id} className="py-2 pr-4 text-rose-600 dark:text-rose-400">
                      {(r.gap_summary.missing || []).slice(0, 4).join(', ') || 'None'}
                    </td>
                  ))}
                </tr>
              </tbody>
            </table>
          </div>
        </motion.div>
      )}

      {/* Staggered Cards */}
      <StaggerGrid className="grid md:grid-cols-2 gap-5">
        {filtered.map((rec) => {
          const isBm = bookmarkedRoles.has(rec.role_id);
          const isCmp = compareIds.includes(rec.role_id);
          return (
            <StaggerItem key={rec.rec_id}>
              <motion.div whileHover={{ y: -4 }} className="card-hover p-6 flex flex-col justify-between gap-4 h-full">
                <div>
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0">
                      <span className="badge bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-300 mb-2">
                        {rec.domain}
                      </span>
                      <h2 className="text-lg font-bold tracking-tight">{rec.role_title}</h2>
                      <p className="text-xs text-slate-500 dark:text-zinc-400 mt-0.5">{rec.experience_level}</p>
                    </div>
                    <ScoreRing
                      score={rec.match_percentage}
                      size={78}
                      strokeWidth={7}
                      color={rec.match_percentage >= 60 ? '#10b981' : '#6366f1'}
                    />
                  </div>

                  <p className="text-xs text-slate-600 dark:text-zinc-400 mt-3 line-clamp-2">{rec.role_description}</p>

                  <div className="grid grid-cols-3 gap-2 mt-4 text-center">
                    <div className="rounded-xl bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-100 dark:border-emerald-500/20 py-2">
                      <p className="text-sm font-bold text-emerald-700 dark:text-emerald-300">{rec.gap_summary.matched_count}</p>
                      <p className="text-[10px] text-emerald-600 dark:text-emerald-400">Matched</p>
                    </div>
                    <div className="rounded-xl bg-amber-50 dark:bg-amber-500/10 border border-amber-100 dark:border-amber-500/20 py-2">
                      <p className="text-sm font-bold text-amber-700 dark:text-amber-300">{rec.gap_summary.partial_count}</p>
                      <p className="text-[10px] text-amber-600 dark:text-amber-400">Partial</p>
                    </div>
                    <div className="rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-100 dark:border-rose-500/20 py-2">
                      <p className="text-sm font-bold text-rose-700 dark:text-rose-300">{rec.gap_summary.missing_count}</p>
                      <p className="text-[10px] text-rose-600 dark:text-rose-400">Missing</p>
                    </div>
                  </div>

                  <div className="mt-3 text-xs text-slate-600 dark:text-zinc-400">
                    <span className="font-semibold text-slate-800 dark:text-zinc-200">Why matched: </span>
                    {(rec.xai_reasons?.positive_reasons || [])[0] || rec.xai_reasons?.summary}
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-100 dark:border-zinc-800 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => toggleBookmark(rec.role_id)}
                      className={`p-2 rounded-lg border text-xs transition ${
                        isBm
                          ? 'bg-indigo-50 border-indigo-200 text-indigo-600 dark:bg-indigo-500/20 dark:border-indigo-500/30 dark:text-indigo-300'
                          : 'border-slate-200 dark:border-zinc-700 text-slate-500 dark:text-zinc-400 hover:bg-slate-50 dark:hover:bg-zinc-800'
                      }`}
                    >
                      <Bookmark className="h-4 w-4" fill={isBm ? 'currentColor' : 'none'} />
                    </button>
                    <button
                      onClick={() => toggleCompare(rec.role_id)}
                      className={`px-2.5 py-1.5 rounded-lg border text-xs font-medium transition ${
                        isCmp
                          ? 'bg-indigo-600 border-indigo-600 text-white'
                          : 'border-slate-200 dark:border-zinc-700 text-slate-600 dark:text-zinc-300 hover:bg-slate-50 dark:hover:bg-zinc-800'
                      }`}
                    >
                      {isCmp ? 'Comparing' : 'Compare'}
                    </button>
                  </div>
                  <div className="flex items-center gap-2">
                    <Link to={`/recommendations/${rec.rec_id}`} className="btn-secondary text-xs py-1.5 px-3">
                      Skill Gap & XAI
                    </Link>
                    <Link to={`/roadmap/${rec.rec_id}`} className="btn-primary text-xs py-1.5 px-3">
                      <BookOpen className="h-3.5 w-3.5" /> Roadmap
                    </Link>
                  </div>
                </div>
              </motion.div>
            </StaggerItem>
          );
        })}
      </StaggerGrid>
    </PageTransition>
  );
}
