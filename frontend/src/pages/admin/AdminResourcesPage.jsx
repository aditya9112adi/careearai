import React, { useEffect, useState } from 'react';
import { Plus, Trash2, ExternalLink } from 'lucide-react';
import { adminAPI, skillAPI } from '../../services/api';
import { ErrorBanner, PageLoader } from '../../components/common/UI';
import { PageTransition } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function AdminResourcesPage() {
  const { addToast } = useToast();
  const [resources, setResources] = useState([]);
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    skill_id: '',
    title: '',
    provider: '',
    resource_type: 'Documentation',
    difficulty_level: 'Beginner',
    estimated_hours: 6,
    resource_url: '',
  });

  const load = () => {
    setLoading(true);
    Promise.all([adminAPI.listResources(), skillAPI.list()])
      .then(([rRes, sRes]) => {
        setResources(rRes.data);
        setSkills(sRes.data);
        if (!form.skill_id && sRes.data.length > 0) {
          setForm((prev) => ({ ...prev, skill_id: String(sRes.data[0].skill_id) }));
        }
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await adminAPI.createResource({
        ...form,
        skill_id: Number(form.skill_id),
        estimated_hours: Number(form.estimated_hours),
      });
      setForm({ ...form, title: '', provider: '', resource_url: '' });
      addToast('Learning resource added.', 'success');
      load();
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this learning resource?')) return;
    try {
      await adminAPI.deleteResource(id);
      addToast('Resource deleted.', 'info');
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
        <h1 className="text-2xl font-bold tracking-tight">Learning Resource Management</h1>
        <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
          Manage verified documentation, courses, tutorials, and technical books.
        </p>
      </div>

      <form onSubmit={handleCreate} className="card p-6 grid sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Skill</label>
          <select className="input" value={form.skill_id} onChange={(e) => setForm({ ...form, skill_id: e.target.value })}>
            {skills.map((s) => (
              <option key={s.skill_id} value={s.skill_id}>{s.skill_name}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Title</label>
          <input required className="input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Provider</label>
          <input required className="input" value={form.provider} onChange={(e) => setForm({ ...form, provider: e.target.value })} />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">URL</label>
          <input required type="url" className="input" placeholder="https://..." value={form.resource_url} onChange={(e) => setForm({ ...form, resource_url: e.target.value })} />
        </div>
        <button type="submit" className="btn-primary">
          <Plus className="h-4 w-4" /> Add Resource
        </button>
      </form>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-zinc-950/60 border-b border-slate-200 dark:border-zinc-800 text-xs uppercase text-slate-500 dark:text-zinc-400">
              <tr>
                <th className="px-5 py-3">Title</th>
                <th className="px-5 py-3">Skill</th>
                <th className="px-5 py-3">Provider</th>
                <th className="px-5 py-3">Type</th>
                <th className="px-5 py-3">Hours</th>
                <th className="px-5 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
              {resources.map((res) => (
                <tr key={res.res_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40">
                  <td className="px-5 py-2.5 font-medium">
                    <a href={res.resource_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:text-indigo-600 dark:hover:text-indigo-400">
                      {res.title} <ExternalLink className="h-3 w-3 text-slate-400" />
                    </a>
                  </td>
                  <td className="px-5 py-2.5 text-xs">{res.skill_name}</td>
                  <td className="px-5 py-2.5 text-xs text-slate-600 dark:text-zinc-400">{res.provider}</td>
                  <td className="px-5 py-2.5 text-xs text-slate-600 dark:text-zinc-400">{res.resource_type}</td>
                  <td className="px-5 py-2.5 text-xs">{res.estimated_hours}h</td>
                  <td className="px-5 py-2.5 text-right">
                    <button onClick={() => handleDelete(res.res_id)} className="p-1 text-slate-400 hover:text-rose-600">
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
