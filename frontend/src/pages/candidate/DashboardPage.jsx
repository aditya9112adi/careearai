import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FileCheck2,
  Tags,
  Compass,
  AlertTriangle,
  Upload,
  ArrowRight,
  Download,
  BookOpen,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { dashboardAPI, resumeAPI } from '../../services/api';
import { EmptyState, ErrorBanner, PageLoader, StatCard } from '../../components/common/UI';
import { PageTransition, StaggerGrid, StaggerItem } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

const PIE_COLORS = ['#6366f1', '#10b981', '#f59e0b', '#06b6d4', '#ec4899'];

export default function DashboardPage() {
  const { addToast } = useToast();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    setError('');
    dashboardAPI
      .candidate()
      .then((res) => setData(res.data))
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleDownloadReport = async () => {
    if (!data?.latest_resume?.resume_id) return;
    try {
      const res = await resumeAPI.downloadReport(data.latest_resume.resume_id);
      const url = URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `career_advisory_v${data.latest_resume.version_number}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
      addToast('Advisory report downloaded.', 'success');
    } catch (err) {
      addToast(err.friendlyMessage || 'Could not generate report.', 'error');
    }
  };

  if (loading) return <PageLoader message="Loading your career intelligence dashboard..." />;
  if (error) return <ErrorBanner message={error} onRetry={load} />;

  if (!data?.has_resume) {
    return (
      <PageTransition className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Candidate Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
            Upload your resume to unlock semantic career matches, skill-gap diagnostics, and a learning roadmap.
          </p>
        </div>
        <EmptyState
          icon={Upload}
          title="No resume analyzed yet"
          description="Upload a PDF or DOCX resume to compute your completeness score, extract normalized technical skills, and generate personalized career recommendations."
          action={
            <Link to="/upload" className="btn-primary px-6 py-3">
              <Upload className="h-4 w-4" /> Upload Your First Resume
            </Link>
          }
        />
      </PageTransition>
    );
  }

  const { stats, latest_resume, top_recommendations, skill_distribution, match_gap_chart, recent_activities } = data;

  return (
    <PageTransition className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Career Readiness Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
            Latest resume:{' '}
            <span className="font-semibold text-slate-800 dark:text-zinc-200">{latest_resume.original_filename}</span>{' '}
            (v{latest_resume.version_number})
          </p>
        </div>
        <div className="flex items-center gap-2.5">
          <button onClick={handleDownloadReport} className="btn-secondary text-xs">
            <Download className="h-4 w-4" /> Advisory PDF
          </button>
          <Link to="/upload" className="btn-primary text-xs">
            <Upload className="h-4 w-4" /> New Version
          </Link>
        </div>
      </div>

      {/* Animated KPI Cards */}
      <StaggerGrid className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StaggerItem>
          <StatCard
            label="Resume Score"
            numericValue={stats.resume_completeness}
            decimals={stats.resume_completeness % 1 !== 0 ? 1 : 0}
            suffix="/100"
            subtitle="Weighted 7-section rubric"
            icon={FileCheck2}
            accent="indigo"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Detected Skills"
            numericValue={stats.detected_skills}
            subtitle={`${skill_distribution.length} taxonomy categories`}
            icon={Tags}
            accent="emerald"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Career Matches"
            numericValue={stats.recommended_careers}
            subtitle="Semantic similarity ranked"
            icon={Compass}
            accent="sky"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Skills to Improve"
            numericValue={stats.skills_to_improve}
            subtitle="For top matched role"
            icon={AlertTriangle}
            accent="amber"
          />
        </StaggerItem>
      </StaggerGrid>

      {/* Charts */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="card p-6 lg:col-span-7">
          <h2 className="text-base font-bold">Matched vs Partial vs Missing Skills</h2>
          <p className="text-xs text-slate-500 dark:text-zinc-400 mt-0.5 mb-4">Top 5 recommended career roles</p>
          {match_gap_chart.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={match_gap_chart}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                  <XAxis dataKey="role" tick={{ fontSize: 11, fill: '#94a3b8' }} />
                  <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#18181b',
                      border: '1px solid #27272a',
                      borderRadius: '12px',
                      color: '#f4f4f5',
                      fontSize: '12px',
                    }}
                  />
                  <Bar dataKey="Matched" fill="#10b981" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="Partial" fill="#f59e0b" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="Missing" fill="#f43f5e" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-sm text-slate-500 py-10 text-center">No recommendation metrics available yet.</p>
          )}
        </div>

        <div className="card p-6 lg:col-span-5">
          <h2 className="text-base font-bold">Skill Distribution</h2>
          <p className="text-xs text-slate-500 dark:text-zinc-400 mt-0.5 mb-4">Grouped by canonical taxonomy category</p>
          {skill_distribution.length > 0 ? (
            <>
              <div className="h-48">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={skill_distribution}
                      dataKey="count"
                      nameKey="category"
                      cx="50%"
                      cy="50%"
                      innerRadius={52}
                      outerRadius={80}
                      paddingAngle={4}
                    >
                      {skill_distribution.map((_, idx) => (
                        <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#18181b',
                        border: '1px solid #27272a',
                        borderRadius: '12px',
                        color: '#f4f4f5',
                        fontSize: '12px',
                      }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-3 space-y-1.5">
                {skill_distribution.map((item, idx) => (
                  <div key={item.category} className="flex items-center justify-between text-xs">
                    <span className="flex items-center gap-2 text-slate-600 dark:text-zinc-400">
                      <span
                        className="h-2.5 w-2.5 rounded-full"
                        style={{ backgroundColor: PIE_COLORS[idx % PIE_COLORS.length] }}
                      />
                      {item.category}
                    </span>
                    <span className="font-bold text-slate-900 dark:text-white">{item.count}</span>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <p className="text-sm text-slate-500 py-10 text-center">No skills detected yet.</p>
          )}
        </div>
      </div>

      {/* Top Recommendations + Suggestions */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="card p-6 lg:col-span-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold">Top Career Recommendations</h2>
            <Link to="/recommendations" className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline inline-flex items-center gap-1">
              View All <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
          <div className="divide-y divide-slate-100 dark:divide-zinc-800/80">
            {top_recommendations.slice(0, 5).map((rec) => (
              <div key={rec.rec_id} className="py-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="text-sm font-bold text-slate-900 dark:text-white">{rec.role_title}</p>
                  <p className="text-xs text-slate-500 dark:text-zinc-400">
                    {rec.domain} • {rec.gap_summary.matched_count} matched · {rec.gap_summary.missing_count} missing
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <div className="text-right">
                    <p className="text-sm font-extrabold text-indigo-600 dark:text-indigo-400">{rec.match_percentage}%</p>
                    <p className="text-[10px] text-slate-400 dark:text-zinc-500">Semantic match</p>
                  </div>
                  <Link to={`/recommendations/${rec.rec_id}`} className="btn-secondary text-xs py-1.5 px-3">
                    Inspect
                  </Link>
                  <Link to={`/roadmap/${rec.rec_id}`} className="btn-primary text-xs py-1.5 px-3">
                    <BookOpen className="h-3.5 w-3.5" /> Roadmap
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-6 lg:col-span-4 space-y-5">
          <div>
            <h2 className="text-base font-bold">Resume Suggestions</h2>
            <ul className="mt-3 space-y-2.5">
              {(latest_resume.suggestions || []).map((s, idx) => (
                <li key={idx} className="text-xs text-slate-600 dark:text-zinc-400 flex items-start gap-2">
                  <span className="h-1.5 w-1.5 rounded-full bg-indigo-500 mt-1.5 shrink-0" />
                  <span>{s}</span>
                </li>
              ))}
            </ul>
            <Link to="/evaluation" className="mt-3 inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline">
              Full evaluation report <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          <div className="pt-4 border-t border-slate-100 dark:border-zinc-800/80">
            <h3 className="text-[11px] font-bold uppercase tracking-wider text-slate-400 dark:text-zinc-500 mb-2.5">
              Recent Activity
            </h3>
            <div className="space-y-2">
              {recent_activities.slice(0, 4).map((act) => (
                <div key={act.id} className="flex items-center justify-between text-xs">
                  <span className="text-slate-600 dark:text-zinc-400 truncate">{act.event_type.replaceAll('_', ' ')}</span>
                  <span className="text-slate-400 dark:text-zinc-500 shrink-0 ml-2">
                    {new Date(act.created_at).toLocaleDateString()}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
