import React, { useEffect, useState } from 'react';
import { Users, FileText, Briefcase, Tags, Library, Sparkles } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import { adminAPI } from '../../services/api';
import { ErrorBanner, PageLoader, StatCard } from '../../components/common/UI';
import { PageTransition, StaggerGrid, StaggerItem } from '../../components/motion/MotionPrimitives';

export default function AdminDashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    adminAPI
      .analytics()
      .then((res) => setData(res.data))
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader message="Loading platform analytics..." />;
  if (error) return <ErrorBanner message={error} />;

  const { counts, roles_by_domain, top_recommended_roles, vector_index } = data;

  return (
    <PageTransition className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Admin Analytics Console</h1>
        <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
          Live platform metrics across candidates, resumes, career roles, skill taxonomy, and vector indexing.
        </p>
      </div>

      <StaggerGrid className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <StaggerItem>
          <StatCard label="Candidates" numericValue={counts.total_candidates} subtitle={`${counts.total_users} total accounts`} icon={Users} accent="indigo" />
        </StaggerItem>
        <StaggerItem>
          <StatCard label="Resumes Analyzed" numericValue={counts.total_resumes} subtitle={`Avg completeness: ${counts.avg_resume_score}/100`} icon={FileText} accent="emerald" />
        </StaggerItem>
        <StaggerItem>
          <StatCard label="Recommendations" numericValue={counts.total_recommendations} subtitle="Generated matches" icon={Sparkles} accent="sky" />
        </StaggerItem>
        <StaggerItem>
          <StatCard label="Job Roles" numericValue={counts.total_roles} subtitle={`Indexed: ${vector_index.indexed_count}`} icon={Briefcase} accent="indigo" />
        </StaggerItem>
        <StaggerItem>
          <StatCard label="Canonical Skills" numericValue={counts.total_skills} subtitle="3 taxonomy categories" icon={Tags} accent="amber" />
        </StaggerItem>
        <StaggerItem>
          <StatCard label="Learning Resources" numericValue={counts.total_resources} subtitle="Verified URLs" icon={Library} accent="emerald" />
        </StaggerItem>
      </StaggerGrid>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h2 className="text-base font-bold mb-4">Job Roles by Domain</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={roles_by_domain}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis dataKey="domain" tick={{ fontSize: 10, fill: '#94a3b8' }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#94a3b8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#18181b', border: '1px solid #27272a', borderRadius: '12px', color: '#f4f4f5', fontSize: '12px' }} />
                <Bar dataKey="count" fill="#6366f1" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-6">
          <h2 className="text-base font-bold mb-4">Most Recommended Roles</h2>
          {top_recommended_roles.length === 0 ? (
            <p className="text-sm text-slate-500 dark:text-zinc-400 py-14 text-center">No recommendations generated yet.</p>
          ) : (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={top_recommended_roles}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                  <XAxis dataKey="role_title" tick={{ fontSize: 10, fill: '#94a3b8' }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#94a3b8' }} />
                  <Tooltip contentStyle={{ backgroundColor: '#18181b', border: '1px solid #27272a', borderRadius: '12px', color: '#f4f4f5', fontSize: '12px' }} />
                  <Bar dataKey="recommendations" fill="#10b981" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      <div className="card p-5 text-xs text-slate-600 dark:text-zinc-400 flex flex-wrap gap-x-8 gap-y-2">
        <span>Embedding backend: <code className="bg-slate-100 dark:bg-zinc-800 px-1.5 py-0.5 rounded font-semibold">{vector_index.embedding_backend}</code></span>
        <span>Vector index backend: <code className="bg-slate-100 dark:bg-zinc-800 px-1.5 py-0.5 rounded font-semibold">{vector_index.vector_index_backend}</code></span>
        <span>Index dimensions: <b className="text-slate-900 dark:text-white">{vector_index.embedding_dim}</b></span>
        <span>Roles indexed: <b className="text-slate-900 dark:text-white">{vector_index.indexed_count}</b></span>
      </div>
    </PageTransition>
  );
}
