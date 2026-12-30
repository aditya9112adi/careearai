import React, { useEffect, useState } from 'react';
import { RefreshCw, Database, ScrollText } from 'lucide-react';
import { adminAPI } from '../../services/api';
import { ErrorBanner, PageLoader } from '../../components/common/UI';
import { PageTransition } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function AdminIndexPage() {
  const { addToast } = useToast();
  const [status, setStatus] = useState(null);
  const [logs, setLogs] = useState([]);
  const [rebuilding, setRebuilding] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    Promise.all([adminAPI.indexStatus(), adminAPI.logs(40)])
      .then(([sRes, lRes]) => {
        setStatus(sRes.data);
        setLogs(lRes.data);
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleRebuild = async () => {
    setRebuilding(true);
    try {
      await adminAPI.rebuildIndex();
      addToast('Vector index rebuilt from database roles!', 'success');
      load();
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    } finally {
      setRebuilding(false);
    }
  };

  if (loading) return <PageLoader />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <PageTransition className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Vector Index & Audit Logs</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
            Monitor embedding/FAISS status, trigger index rebuilds, and inspect system logs.
          </p>
        </div>
        <button disabled={rebuilding} onClick={handleRebuild} className="btn-primary text-xs">
          <RefreshCw className={`h-4 w-4 ${rebuilding ? 'animate-spin' : ''}`} />
          Rebuild Vector Index
        </button>
      </div>

      <div className="card p-6 grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div>
          <p className="text-xs text-slate-500 dark:text-zinc-400 flex items-center gap-1.5">
            <Database className="h-3.5 w-3.5" /> Embedding Backend
          </p>
          <p className="text-sm font-bold mt-1">{status.embedding_backend}</p>
        </div>
        <div>
          <p className="text-xs text-slate-500 dark:text-zinc-400">Index Backend</p>
          <p className="text-sm font-bold mt-1">{status.vector_index_backend}</p>
        </div>
        <div>
          <p className="text-xs text-slate-500 dark:text-zinc-400">Indexed Roles</p>
          <p className="text-2xl font-extrabold text-indigo-600 dark:text-indigo-400 mt-0.5">{status.indexed_count}</p>
        </div>
        <div>
          <p className="text-xs text-slate-500 dark:text-zinc-400">Vector Dimensions</p>
          <p className="text-2xl font-extrabold mt-0.5">{status.embedding_dim}</p>
        </div>
      </div>

      <div className="card p-6">
        <h2 className="text-base font-bold flex items-center gap-2 mb-4">
          <ScrollText className="h-4 w-4 text-indigo-500" /> Recent Processing & Audit Logs
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 dark:bg-zinc-950/60 border-b border-slate-200 dark:border-zinc-800 uppercase text-slate-500 dark:text-zinc-400">
              <tr>
                <th className="px-4 py-2.5">Timestamp</th>
                <th className="px-4 py-2.5">Event</th>
                <th className="px-4 py-2.5">Resource</th>
                <th className="px-4 py-2.5">Metadata (No PII)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
              {logs.map((log) => (
                <tr key={log.id}>
                  <td className="px-4 py-2.5 text-slate-500 dark:text-zinc-400 whitespace-nowrap">
                    {new Date(log.created_at).toLocaleString()}
                  </td>
                  <td className="px-4 py-2.5 font-semibold">{log.event_type}</td>
                  <td className="px-4 py-2.5 font-mono text-slate-500 dark:text-zinc-400">{log.resource_id || '—'}</td>
                  <td className="px-4 py-2.5 font-mono text-slate-500 dark:text-zinc-400 truncate max-w-md">
                    {JSON.stringify(log.details)}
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
