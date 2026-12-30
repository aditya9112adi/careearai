import React, { useEffect, useState } from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { adminAPI, skillAPI } from '../../services/api';
import { ErrorBanner, PageLoader } from '../../components/common/UI';
import { PageTransition } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function AdminSkillsPage() {
  const { addToast } = useToast();
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    skill_name: '',
    category: 'Frameworks and Technologies',
    aliasesText: '',
  });

  const load = () => {
    setLoading(true);
    skillAPI
      .list()
      .then((res) => setSkills(res.data))
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    try {
      await adminAPI.createSkill({
        skill_name: form.skill_name,
        category: form.category,
        normalized_alias: form.aliasesText.split(',').map((s) => s.trim()).filter(Boolean),
      });
      setForm({ skill_name: '', category: 'Frameworks and Technologies', aliasesText: '' });
      addToast('Skill added to canonical taxonomy.', 'success');
      load();
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Remove this skill from taxonomy?')) return;
    try {
      await adminAPI.deleteSkill(id);
      addToast('Skill removed.', 'info');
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
        <h1 className="text-2xl font-bold tracking-tight">Skill Taxonomy & Aliases</h1>
        <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
          Add canonical skills and comma-separated aliases without modifying application source code.
        </p>
      </div>

      <form onSubmit={handleAdd} className="card p-6 grid sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Canonical Name</label>
          <input required className="input" placeholder="e.g., Rust" value={form.skill_name} onChange={(e) => setForm({ ...form, skill_name: e.target.value })} />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Category</label>
          <select className="input" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
            <option>Programming Languages</option>
            <option>Frameworks and Technologies</option>
            <option>Technical Domains</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">Aliases (comma-separated)</label>
          <input className="input" placeholder="rustlang, cargo" value={form.aliasesText} onChange={(e) => setForm({ ...form, aliasesText: e.target.value })} />
        </div>
        <button type="submit" className="btn-primary">
          <Plus className="h-4 w-4" /> Add Skill
        </button>
      </form>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-zinc-950/60 border-b border-slate-200 dark:border-zinc-800 text-xs uppercase text-slate-500 dark:text-zinc-400">
              <tr>
                <th className="px-5 py-3">ID</th>
                <th className="px-5 py-3">Skill Name</th>
                <th className="px-5 py-3">Category</th>
                <th className="px-5 py-3">Aliases</th>
                <th className="px-5 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
              {skills.map((s) => (
                <tr key={s.skill_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40">
                  <td className="px-5 py-2.5 text-xs text-slate-400">#{s.skill_id}</td>
                  <td className="px-5 py-2.5 font-semibold">{s.skill_name}</td>
                  <td className="px-5 py-2.5 text-xs text-slate-600 dark:text-zinc-400">{s.category}</td>
                  <td className="px-5 py-2.5 text-xs text-slate-500 dark:text-zinc-400">
                    {(s.normalized_alias || []).join(', ') || '—'}
                  </td>
                  <td className="px-5 py-2.5 text-right">
                    <button onClick={() => handleDelete(s.skill_id)} className="p-1 text-slate-400 hover:text-rose-600">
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
