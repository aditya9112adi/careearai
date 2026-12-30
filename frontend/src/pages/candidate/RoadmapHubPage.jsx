import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { BookOpen, Upload, Compass, ArrowRight, CheckCircle2 } from 'lucide-react';
import { careerAPI, resumeAPI } from '../../services/api';
import { EmptyState, ErrorBanner, PageLoader } from '../../components/common/UI';
import { PageTransition, ScoreRing, SpotlightCard } from '../../components/motion/MotionPrimitives';

export default function RoadmapHubPage() {
  const navigate = useNavigate();
  const [resumes, setResumes] = useState([]);
  const [recs, setRecs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    resumeAPI
      .list()
      .then((res) => {
        setResumes(res.data);
        if (res.data.length > 0) {
          return careerAPI.byResume(res.data[0].resume_id).then((r) => setRecs(r.data));
        }
        return null;
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader message="Loading your personalized learning roadmaps..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!resumes.length || !recs.length) {
    return (
      <EmptyState
        icon={BookOpen}
        title="No learning roadmaps generated yet"
        description="Upload your resume to generate personalized step-by-step re-education roadmaps for your top career matches."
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
          <h1 className="text-2xl font-bold tracking-tight">Personalized Learning Roadmaps</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
            Select a target career role to explore its PriorityScore-ordered upskilling path and verified resources.
          </p>
        </div>
        <Link to="/progress" className="btn-secondary text-xs">
          <CheckCircle2 className="h-4 w-4 text-emerald-500" /> View My Progress
        </Link>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
        {recs.map((rec) => (
          <SpotlightCard
            key={rec.rec_id}
            onClick={() => navigate(`/roadmap/${rec.rec_id}`)}
            className="p-6 cursor-pointer flex flex-col justify-between gap-4"
          >
            <div>
              <div className="flex items-start justify-between gap-3">
                <div>
                  <span className="badge bg-indigo-50 text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300 mb-2">
                    {rec.domain}
                  </span>
                  <h2 className="text-lg font-bold text-slate-900 dark:text-white">{rec.role_title}</h2>
                </div>
                <ScoreRing score={rec.match_percentage} size={68} strokeWidth={6} color="#6366f1" />
              </div>

              <div className="mt-4 flex items-center gap-3 text-xs text-slate-600 dark:text-zinc-400">
                <span>
                  <b className="text-rose-600 dark:text-rose-400">{rec.gap_summary?.missing_count || 0}</b> missing
                </span>
                <span>•</span>
                <span>
                  <b className="text-amber-600 dark:text-amber-400">{rec.gap_summary?.partial_count || 0}</b> partial
                </span>
                <span>•</span>
                <span>
                  <b className="text-emerald-600 dark:text-emerald-400">{rec.gap_summary?.matched_count || 0}</b> matched
                </span>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-100 dark:border-zinc-800 flex items-center justify-between text-xs font-semibold text-indigo-600 dark:text-indigo-400">
              <span className="inline-flex items-center gap-1.5">
                <Compass className="h-3.5 w-3.5" /> Open Roadmap
              </span>
              <ArrowRight className="h-4 w-4" />
            </div>
          </SpotlightCard>
        ))}
      </div>
    </PageTransition>
  );
}
