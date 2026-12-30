import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, Bookmark, CheckCircle2, ExternalLink } from 'lucide-react';
import { bookmarkAPI, learningAPI } from '../../services/api';
import { ErrorBanner, PageLoader, StatCard } from '../../components/common/UI';
import { PageTransition, StaggerGrid, StaggerItem } from '../../components/motion/MotionPrimitives';

export default function ProgressPage() {
  const [progress, setProgress] = useState([]);
  const [bookmarks, setBookmarks] = useState({ roles: [], resources: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([learningAPI.progress(), bookmarkAPI.list()])
      .then(([pRes, bRes]) => {
        setProgress(pRes.data);
        setBookmarks(bRes.data);
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader message="Loading your learning progress..." />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <PageTransition className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Learning Progress & Bookmarks</h1>
        <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
          Track completed learning items and revisit bookmarked careers and resources.
        </p>
      </div>

      <StaggerGrid className="grid md:grid-cols-3 gap-4">
        <StaggerItem>
          <StatCard label="Completed Items" numericValue={progress.length} icon={CheckCircle2} accent="emerald" />
        </StaggerItem>
        <StaggerItem>
          <StatCard label="Bookmarked Roles" numericValue={bookmarks.roles.length} icon={Bookmark} accent="indigo" />
        </StaggerItem>
        <StaggerItem>
          <StatCard label="Bookmarked Resources" numericValue={bookmarks.resources.length} icon={BookOpen} accent="sky" />
        </StaggerItem>
      </StaggerGrid>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h2 className="text-base font-bold flex items-center gap-2 mb-4">
            <Bookmark className="h-4 w-4 text-indigo-500" /> Bookmarked Career Roles
          </h2>
          {bookmarks.roles.length === 0 ? (
            <p className="text-sm text-slate-500 dark:text-zinc-400">
              No bookmarked roles yet. Explore{' '}
              <Link className="text-indigo-600 dark:text-indigo-400 font-semibold hover:underline" to="/recommendations">
                Career Matches
              </Link>.
            </p>
          ) : (
            <div className="space-y-2.5">
              {bookmarks.roles.map((r) => (
                <div
                  key={r.bookmark_id}
                  className="rounded-xl border border-slate-200/80 dark:border-zinc-800 bg-slate-50/70 dark:bg-zinc-950/50 p-3.5 flex items-center justify-between"
                >
                  <div>
                    <p className="text-sm font-semibold">{r.role_title}</p>
                    <p className="text-xs text-slate-500 dark:text-zinc-400">{r.domain}</p>
                  </div>
                  <Link to="/recommendations" className="btn-secondary text-xs py-1.5 px-3">View</Link>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card p-6">
          <h2 className="text-base font-bold flex items-center gap-2 mb-4">
            <BookOpen className="h-4 w-4 text-emerald-500" /> Bookmarked Learning Resources
          </h2>
          {bookmarks.resources.length === 0 ? (
            <p className="text-sm text-slate-500 dark:text-zinc-400">
              No bookmarked resources yet. Open a career roadmap to save study links.
            </p>
          ) : (
            <div className="space-y-2.5">
              {bookmarks.resources.map((res) => (
                <div
                  key={res.bookmark_id}
                  className="rounded-xl border border-slate-200/80 dark:border-zinc-800 bg-slate-50/70 dark:bg-zinc-950/50 p-3.5 flex items-center justify-between gap-3"
                >
                  <div className="min-w-0">
                    <p className="text-sm font-semibold truncate">{res.title}</p>
                    <p className="text-xs text-slate-500 dark:text-zinc-400">{res.provider}</p>
                  </div>
                  <a href={res.resource_url} target="_blank" rel="noreferrer" className="btn-secondary text-xs py-1.5 px-3 shrink-0">
                    Open <ExternalLink className="h-3 w-3" />
                  </a>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="card p-6">
        <h2 className="text-base font-bold flex items-center gap-2 mb-4">
          <CheckCircle2 className="h-4 w-4 text-emerald-500" /> Recent Completions
        </h2>
        {progress.length === 0 ? (
          <p className="text-sm text-slate-500 dark:text-zinc-400">
            Mark resources complete inside any career roadmap to track your progress here.
          </p>
        ) : (
          <div className="space-y-2">
            {progress.map((p) => (
              <div key={p.id} className="flex items-center justify-between text-xs border-b border-slate-100 dark:border-zinc-800 py-2.5">
                <span className="font-medium text-slate-700 dark:text-zinc-300">
                  {p.item_type} #{p.res_id || p.skill_id} —{' '}
                  <span className="text-emerald-600 dark:text-emerald-400 capitalize font-semibold">{p.status}</span>
                </span>
                <span className="text-slate-400 dark:text-zinc-500">{new Date(p.completed_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </PageTransition>
  );
}
