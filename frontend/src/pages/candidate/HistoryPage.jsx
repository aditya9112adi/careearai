import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { History, Trash2, GitCompare, Upload, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { resumeAPI } from '../../services/api';
import { EmptyState, ErrorBanner, PageLoader } from '../../components/common/UI';
import { PageTransition } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function HistoryPage() {
  const { addToast } = useToast();
  const [resumes, setResumes] = useState([]);
  const [oldId, setOldId] = useState('');
  const [newId, setNewId] = useState('');
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [comparing, setComparing] = useState(false);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    resumeAPI
      .list()
      .then((res) => {
        setResumes(res.data);
        if (res.data.length >= 2) {
          setNewId(res.data[0].resume_id);
          setOldId(res.data[1].resume_id);
        }
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleCompare = async () => {
    if (!oldId || !newId || oldId === newId) return;
    setComparing(true);
    try {
      const res = await resumeAPI.compare(oldId, newId);
      setComparison(res.data);
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    } finally {
      setComparing(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this resume version and its associated recommendations?')) return;
    try {
      await resumeAPI.remove(id);
      addToast('Resume deleted.', 'info');
      setComparison(null);
      load();
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  if (loading) return <PageLoader message="Loading resume history..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!resumes.length) {
    return (
      <EmptyState
        icon={History}
        title="No upload history yet"
        description="Upload resumes over time to compare your skill growth and readiness improvements."
        action={
          <Link to="/upload" className="btn-primary">
            <Upload className="h-4 w-4" /> Upload Resume
          </Link>
        }
      />
    );
  }

  return (
    <PageTransition className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Resume History & Re-Analysis</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
            Compare previous and updated resume versions to verify newly acquired skills and readiness deltas.
          </p>
        </div>
        <Link to="/upload" className="btn-primary text-xs">
          <Upload className="h-4 w-4" /> Upload Updated Resume
        </Link>
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-zinc-950/60 border-b border-slate-200 dark:border-zinc-800 text-xs uppercase tracking-wider text-slate-500 dark:text-zinc-400">
              <tr>
                <th className="px-5 py-3">Version</th>
                <th className="px-5 py-3">Filename</th>
                <th className="px-5 py-3">Score</th>
                <th className="px-5 py-3">Method</th>
                <th className="px-5 py-3">Uploaded</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
              {resumes.map((r) => (
                <tr key={r.resume_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40">
                  <td className="px-5 py-3.5 font-bold text-indigo-600 dark:text-indigo-400">v{r.version_number}</td>
                  <td className="px-5 py-3.5 font-medium">{r.original_filename}</td>
                  <td className="px-5 py-3.5 font-semibold">{r.eval_score}/100</td>
                  <td className="px-5 py-3.5 text-xs text-slate-500 dark:text-zinc-400">{r.extraction_method}</td>
                  <td className="px-5 py-3.5 text-xs text-slate-500 dark:text-zinc-400">
                    {new Date(r.uploaded_at).toLocaleString()}
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    <button
                      onClick={() => handleDelete(r.resume_id)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-500/10 transition"
                      title="Delete version"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {resumes.length >= 2 && (
        <div className="card p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <h2 className="text-base font-bold flex items-center gap-2">
              <GitCompare className="h-5 w-5 text-indigo-500" /> Compare Resume Versions
            </h2>
            <div className="flex flex-wrap items-center gap-3">
              <select className="input w-auto text-xs" value={oldId} onChange={(e) => setOldId(e.target.value)}>
                {resumes.map((r) => (
                  <option key={r.resume_id} value={r.resume_id}>
                    Previous: v{r.version_number} ({r.original_filename})
                  </option>
                ))}
              </select>
              <select className="input w-auto text-xs" value={newId} onChange={(e) => setNewId(e.target.value)}>
                {resumes.map((r) => (
                  <option key={r.resume_id} value={r.resume_id}>
                    Updated: v{r.version_number} ({r.original_filename})
                  </option>
                ))}
              </select>
              <button disabled={comparing || oldId === newId} onClick={handleCompare} className="btn-primary text-xs">
                {comparing ? 'Comparing...' : 'Compare Versions'}
              </button>
            </div>
          </div>

          {comparison && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-4 pt-4 border-t border-slate-100 dark:border-zinc-800">
              <div className="grid sm:grid-cols-3 gap-4">
                <div className="rounded-xl bg-slate-50 dark:bg-zinc-950 border border-slate-200 dark:border-zinc-800 p-4">
                  <p className="text-xs text-slate-500 dark:text-zinc-400">Completeness Score Delta</p>
                  <p
                    className={`text-2xl font-extrabold mt-1 inline-flex items-center gap-1 ${
                      comparison.eval_score_delta >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'
                    }`}
                  >
                    {comparison.eval_score_delta >= 0 ? <ArrowUpRight className="h-5 w-5" /> : <ArrowDownRight className="h-5 w-5" />}
                    {comparison.eval_score_delta > 0 ? `+${comparison.eval_score_delta}` : comparison.eval_score_delta}
                  </p>
                </div>
                <div className="rounded-xl bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-100 dark:border-emerald-500/20 p-4">
                  <p className="text-xs text-emerald-700 dark:text-emerald-300 font-medium">Newly Acquired Skills</p>
                  <p className="text-sm font-semibold text-emerald-900 dark:text-emerald-200 mt-1">
                    {comparison.newly_acquired_skills.join(', ') || 'None detected'}
                  </p>
                </div>
                <div className="rounded-xl bg-indigo-50 dark:bg-indigo-500/10 border border-indigo-100 dark:border-indigo-500/20 p-4">
                  <p className="text-xs text-indigo-700 dark:text-indigo-300 font-medium">Retained Skills</p>
                  <p className="text-2xl font-extrabold text-indigo-700 dark:text-indigo-300 mt-1">
                    {comparison.retained_skills.length}
                  </p>
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead>
                    <tr className="border-b border-slate-200 dark:border-zinc-800 text-slate-500 dark:text-zinc-400 uppercase">
                      <th className="py-2 pr-4">Role</th>
                      <th className="py-2 pr-4">Old Match</th>
                      <th className="py-2 pr-4">New Match</th>
                      <th className="py-2 pr-4">Match Delta</th>
                      <th className="py-2">Readiness Delta</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                    {comparison.role_deltas.map((d) => (
                      <tr key={d.role_id}>
                        <td className="py-2.5 pr-4 font-semibold">{d.role_title}</td>
                        <td className="py-2.5 pr-4">{d.old_match_pct}%</td>
                        <td className="py-2.5 pr-4 font-bold text-indigo-600 dark:text-indigo-400">{d.new_match_pct}%</td>
                        <td className={`py-2.5 pr-4 font-semibold ${d.match_delta >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'}`}>
                          {d.match_delta > 0 ? `+${d.match_delta}%` : `${d.match_delta}%`}
                        </td>
                        <td className={`py-2.5 font-semibold ${d.readiness_delta >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'}`}>
                          {d.readiness_delta > 0 ? `+${d.readiness_delta}%` : `${d.readiness_delta}%`}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </motion.div>
          )}
        </div>
      )}
    </PageTransition>
  );
}
