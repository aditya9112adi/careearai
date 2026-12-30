import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft, ExternalLink, CheckCircle2, Circle, Bookmark, Clock } from 'lucide-react';
import { bookmarkAPI, learningAPI } from '../../services/api';
import { ErrorBanner, GapBadge, PageLoader } from '../../components/common/UI';
import { EASE_PREMIUM, PageTransition, ScoreRing } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function RoadmapPage() {
  const { recId } = useParams();
  const { addToast } = useToast();
  const [roadmap, setRoadmap] = useState(null);
  const [bookmarkedRes, setBookmarkedRes] = useState(new Set());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    Promise.all([learningAPI.roadmap(recId), bookmarkAPI.list()])
      .then(([rmRes, bmRes]) => {
        setRoadmap(rmRes.data);
        setBookmarkedRes(new Set((bmRes.data.resources || []).map((r) => r.res_id)));
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [recId]);

  const toggleResourceDone = async (resId, currentDone) => {
    try {
      await learningAPI.toggleProgress({
        item_type: 'RESOURCE',
        res_id: resId,
        status: currentDone ? 'not_started' : 'completed',
      });
      addToast(currentDone ? 'Marked as not started.' : 'Resource marked complete!', 'success');
      load();
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  const toggleBookmark = async (resId) => {
    try {
      const res = await bookmarkAPI.toggle('RESOURCE', resId);
      setBookmarkedRes((prev) => {
        const next = new Set(prev);
        if (res.data.bookmarked) next.add(resId);
        else next.delete(resId);
        return next;
      });
      addToast(res.data.bookmarked ? 'Resource bookmarked.' : 'Bookmark removed.', 'info');
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  if (loading) return <PageLoader message="Generating sequential re-education roadmap..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!roadmap) return null;

  return (
    <PageTransition className="space-y-6">
      <Link
        to={`/recommendations/${recId}`}
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 dark:text-zinc-400 hover:text-indigo-600 dark:hover:text-indigo-400"
      >
        <ArrowLeft className="h-3.5 w-3.5" /> Back to {roadmap.role_title} Details
      </Link>

      <div className="card p-6 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <span className="badge bg-indigo-50 text-indigo-700 border border-indigo-200 dark:bg-indigo-500/15 dark:text-indigo-300 dark:border-indigo-500/30 mb-2">
            Personalized Re-Education Journey
          </span>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Target Role: {roadmap.role_title}</h1>
          <p className="text-xs text-slate-500 dark:text-zinc-400 mt-1.5">
            Sequenced by Foundational Required → Required → Preferred. Every link points to verified official resources.
          </p>
          <div className="mt-4 flex items-center gap-4 text-xs text-slate-600 dark:text-zinc-400">
            <span className="inline-flex items-center gap-1.5">
              <Clock className="h-3.5 w-3.5 text-indigo-500" /> {roadmap.total_estimated_hours}h estimated study
            </span>
            <span>•</span>
            <span>{roadmap.completed_resources}/{roadmap.total_resources} resources completed</span>
          </div>
        </div>
        <div className="shrink-0">
          <ScoreRing score={roadmap.progress_pct} size={112} strokeWidth={9} label="Complete" color="#10b981" />
        </div>
      </div>

      {/* Connected vertical timeline */}
      <div className="relative pl-6 sm:pl-10 space-y-5 before:content-[''] before:absolute before:left-[17px] sm:before:left-[23px] before:top-4 before:bottom-4 before:w-0.5 before:bg-gradient-to-b before:from-indigo-500 before:via-violet-500/60 before:to-slate-300 dark:before:to-zinc-800">
        {roadmap.steps.length === 0 ? (
          <div className="card p-8 text-center">
            <CheckCircle2 className="h-10 w-10 text-emerald-500 mx-auto mb-2" />
            <p className="font-bold">All target skills matched!</p>
            <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
              No missing or partial skills remain for this role.
            </p>
          </div>
        ) : (
          roadmap.steps.map((step, idx) => (
            <motion.div
              key={step.skill_id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.35, delay: idx * 0.05, ease: EASE_PREMIUM }}
              className="relative"
            >
              <div className="absolute -left-6 sm:-left-10 top-5 h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white font-bold text-xs flex items-center justify-center shadow-glow z-10">
                {step.step_number}
              </div>

              <div className="card-hover p-6">
                <div className="flex flex-wrap items-center gap-2 mb-1.5">
                  <h2 className="text-base font-bold">{step.skill_name}</h2>
                  <GapBadge classification={step.classification} />
                  <span className="badge bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
                    {step.priority_label}
                  </span>
                </div>
                <p className="text-xs text-slate-500 dark:text-zinc-400">{step.reason}</p>

                {step.resources.length > 0 ? (
                  <div className="mt-4 grid md:grid-cols-2 gap-3">
                    {step.resources.map((res) => {
                      const isBm = bookmarkedRes.has(res.res_id);
                      return (
                        <motion.div
                          key={res.res_id}
                          layout
                          className={`rounded-xl border p-4 flex items-start justify-between gap-3 transition ${
                            res.completed
                              ? 'bg-emerald-50/70 border-emerald-200 dark:bg-emerald-500/10 dark:border-emerald-500/30'
                              : 'bg-slate-50/80 border-slate-200/80 dark:bg-zinc-950/50 dark:border-zinc-800 hover:border-indigo-400/50'
                          }`}
                        >
                          <button
                            onClick={() => toggleResourceDone(res.res_id, res.completed)}
                            className="mt-0.5 shrink-0 transition-transform active:scale-90"
                            title={res.completed ? 'Mark incomplete' : 'Mark complete'}
                          >
                            {res.completed ? (
                              <CheckCircle2 className="h-5 w-5 text-emerald-500" />
                            ) : (
                              <Circle className="h-5 w-5 text-slate-300 dark:text-zinc-600 hover:text-indigo-500" />
                            )}
                          </button>
                          <div className="flex-1 min-w-0">
                            <a
                              href={res.resource_url}
                              target="_blank"
                              rel="noreferrer"
                              className="text-sm font-semibold hover:text-indigo-600 dark:hover:text-indigo-400 inline-flex items-center gap-1"
                            >
                              <span className="truncate">{res.title}</span>
                              <ExternalLink className="h-3.5 w-3.5 shrink-0 text-slate-400" />
                            </a>
                            <p className="text-xs text-slate-500 dark:text-zinc-400 mt-0.5">
                              {res.provider} • {res.resource_type} • {res.difficulty_level} • {res.estimated_hours}h
                            </p>
                          </div>
                          <button
                            onClick={() => toggleBookmark(res.res_id)}
                            className={`p-1.5 rounded-lg transition ${
                              isBm ? 'text-indigo-500' : 'text-slate-400 hover:text-slate-700 dark:hover:text-zinc-200'
                            }`}
                          >
                            <Bookmark className="h-4 w-4" fill={isBm ? 'currentColor' : 'none'} />
                          </button>
                        </motion.div>
                      );
                    })}
                  </div>
                ) : (
                  <p className="mt-3 text-xs text-slate-400 dark:text-zinc-500 italic">
                    No curated resource linked yet for this skill.
                  </p>
                )}
              </div>
            </motion.div>
          ))
        )}
      </div>
    </PageTransition>
  );
}
