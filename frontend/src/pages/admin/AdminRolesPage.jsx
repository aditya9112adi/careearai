import React, { useEffect, useState } from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { adminAPI, careerAPI } from '../../services/api';
import { ErrorBanner, PageLoader } from '../../components/common/UI';
import { PageTransition } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function AdminRolesPage() {
  const { addToast } = useToast();
  const [roles, setRoles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    role_title: '',
    domain: 'Software Engineering',
    experience_level: 'Mid-Level',
    description: '',
  });

  const load = () => {
    setLoading(true);
    careerAPI
      .listRoles()
      .then((res) => setRoles(res.data))
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await adminAPI.createRole(form);
      setForm({ role_title: '', domain: 'Software Engineering', experience_level: 'Mid-Level', description: '' });
      addToast('Job role created and vector index rebuilt!', 'success');
      load();
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this job role and rebuild vector index?')) return;
    try {
      await adminAPI.deleteRole(id);
      addToast('Role deleted.', 'info');
      load();
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  if (loading) return <PageLoader />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <PageTransition className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Job Role Management</h1>
        <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
          Create or remove role definitions. Vector embeddings automatically synchronize with the database.
        </p>
      </div>

      <form onSubmit={handleCreate} className="card p-6 grid sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Role Title</label>
          <input required className="input" placeholder="Site Reliability Engineer" value={form.role_title} onChange={(e) => setForm({ ...form, role_title: e.target.value })} />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Domain</label>
          <input required className="input" value={form.domain} onChange={(e) => setForm({ ...form, domain: e.target.value })} />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Experience Level</label>
          <input required className="input" value={form.experience_level} onChange={(e) => setForm({ ...form, experience_level: e.target.value })} />
        </div>
        <button type="submit" className="btn-primary">
          <Plus className="h-4 w-4" /> Add Role
        </button>
        <div className="sm:col-span-2 lg:col-span-4">
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Job Description</label>
          <textarea required minLength={10} rows={2} className="input" placeholder="Describe core responsibilities and target stack..." value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        </div>
      </form>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-zinc-950/60 border-b border-slate-200 dark:border-zinc-800 text-xs uppercase text-slate-500 dark:text-zinc-400">
              <tr>
                <th className="px-5 py-3">Role Title</th>
                <th className="px-5 py-3">Domain</th>
                <th className="px-5 py-3">Level</th>
                <th className="px-5 py-3">Mapped Skills</th>
                <th className="px-5 py-3">Vector ID</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
              {roles.map((r) => (
                <tr key={r.role_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40">
                  <td className="px-5 py-3 font-semibold">{r.role_title}</td>
                  <td className="px-5 py-3 text-xs text-slate-600 dark:text-zinc-400">{r.domain}</td>
                  <td className="px-5 py-3 text-xs text-slate-600 dark:text-zinc-400">{r.experience_level}</td>
                  <td className="px-5 py-3 text-xs">{r.skills.length} skills</td>
                  <td className="px-5 py-3 text-xs font-mono text-slate-500 dark:text-zinc-400">#{r.faiss_vector_id}</td>
                  <td className="px-5 py-3 text-right">
                    <button onClick={() => handleDelete(r.role_id)} className="p-1.5 text-slate-400 hover:text-rose-600">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </PageTransition>
  );
}
