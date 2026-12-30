import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FileCheck2, Save, Download, AlertTriangle, Plus, X, Upload } from 'lucide-react';
import { resumeAPI, skillAPI } from '../../services/api';
import { EmptyState, ErrorBanner, PageLoader } from '../../components/common/UI';
import { EASE_PREMIUM, PageTransition, ScoreRing } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

export default function EvaluationPage() {
  const { addToast } = useToast();
  const [resumes, setResumes] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [detail, setDetail] = useState(null);
  const [profile, setProfile] = useState(null);
  const [taxonomy, setTaxonomy] = useState([]);
  const [newSkillId, setNewSkillId] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([resumeAPI.list(), skillAPI.list()])
      .then(([rRes, sRes]) => {
        setResumes(rRes.data);
        setTaxonomy(sRes.data);
        if (rRes.data.length > 0) setSelectedId(rRes.data[0].resume_id);
        else setLoading(false);
      })
      .catch((err) => {
        setError(err.friendlyMessage);
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    setLoading(true);
    resumeAPI
      .get(selectedId)
      .then((res) => {
        setDetail(res.data);
        setProfile(JSON.parse(JSON.stringify(res.data.structured_profile || {})));
      })
      .catch((err) => setError(err.friendlyMessage))
      .finally(() => setLoading(false));
  }, [selectedId]);

  const handleSaveProfile = async () => {
    if (!detail || !profile) return;
    setSaving(true);
    try {
      const res = await resumeAPI.updateProfile(detail.resume_id, profile);
      setDetail(res.data);
      setProfile(JSON.parse(JSON.stringify(res.data.structured_profile || {})));
      addToast('Profile updated! Evaluation and career matches recalculated.', 'success');
    } catch (err) {
      addToast(err.friendlyMessage, 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleAddSkill = () => {
    const sk = taxonomy.find((s) => String(s.skill_id) === String(newSkillId));
    if (!sk) return;
    const existing = profile.skills || [];
    if (existing.some((e) => e.skill_name === sk.skill_name)) return;
    setProfile({
      ...profile,
      skills: [
        ...existing,
        { skill_id: sk.skill_id, skill_name: sk.skill_name, category: sk.category, matched_term: 'manual_verify' },
      ],
    });
    setNewSkillId('');
  };

  const handleRemoveSkill = (skillName) => {
    setProfile({
      ...profile,
      skills: (profile.skills || []).filter((s) => s.skill_name !== skillName),
    });
  };

  const handleDownloadPdf = async () => {
    if (!detail) return;
    const res = await resumeAPI.downloadReport(detail.resume_id);
    const url = URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = `career_advisory_v${detail.version_number}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (loading) return <PageLoader message="Loading resume evaluation..." />;
  if (error) return <ErrorBanner message={error} />;
  if (!resumes.length) {
    return (
      <EmptyState
        icon={FileCheck2}
        title="No resume to evaluate"
        description="Upload a resume first to view section-by-section scoring and edit extracted profile details."
        action={
          <Link to="/upload" className="btn-primary">
            <Upload className="h-4 w-4" /> Upload Resume
          </Link>
        }
      />
    );
  }

  const evalData = detail?.eval_details || {};
  const sections = evalData.section_scores || {};
  const personal = profile?.personal_info || {};

  return (
    <PageTransition className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Resume Evaluation & Extracted Profile</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
            Review section scores, verify extracted fields, and add any missed skills to recalculate matches.
          </p>
        </div>
        <div className="flex items-center gap-2.5">
          <select
            className="input w-auto text-xs"
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
          >
            {resumes.map((r) => (
              <option key={r.resume_id} value={r.resume_id}>
                v{r.version_number} — {r.original_filename}
              </option>
            ))}
          </select>
          <button onClick={handleDownloadPdf} className="btn-secondary text-xs">
            <Download className="h-4 w-4" /> PDF Report
          </button>
        </div>
      </div>

      {/* Circular Score + Breakdown */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="card p-6 lg:col-span-4 flex flex-col items-center text-center justify-between">
          <p className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
            Completeness Score
          </p>
          <div className="my-4">
            <ScoreRing score={detail.eval_score} size={148} strokeWidth={12} label="out of 100" color="#6366f1" />
          </div>
          <p className="text-[11px] text-slate-500 dark:text-zinc-400">{evalData.scoring_formula}</p>
          <div className="w-full mt-5 pt-4 border-t border-slate-100 dark:border-zinc-800 text-xs text-slate-600 dark:text-zinc-400 space-y-1">
            <p>
              Method:{' '}
              <code className="bg-slate-100 dark:bg-zinc-800 px-1.5 py-0.5 rounded">{detail.extraction_method}</code>
            </p>
            <p>
              Layout:{' '}
              <code className="bg-slate-100 dark:bg-zinc-800 px-1.5 py-0.5 rounded">{profile?.layout_mode || 'single_column'}</code>
            </p>
            <p>Skills detected: <b className="text-slate-900 dark:text-white">{evalData.technical_skill_count || 0}</b></p>
            <p>Project quality: <b className="text-slate-900 dark:text-white">{evalData.project_quality_score || 0}%</b></p>
            {profile?.pii_audit && (
              <p className="text-emerald-600 dark:text-emerald-400 font-medium">
                PII redacted pre-embedding ({(profile.pii_audit.emails_redacted || 0) + (profile.pii_audit.phones_redacted || 0) + (profile.pii_audit.names_redacted || 0)} tokens)
              </p>
            )}
          </div>
        </div>

        <div className="card p-6 lg:col-span-8">
          <h2 className="text-base font-bold mb-4">Section Breakdown</h2>
          <div className="grid sm:grid-cols-2 gap-4">
            {Object.entries(sections).map(([key, val], idx) => (
              <div key={key} className="space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium text-slate-700 dark:text-zinc-300 capitalize">
                    {key.replaceAll('_', ' ')}
                  </span>
                  <span className="font-bold text-slate-900 dark:text-white">
                    {val.score} / {val.max} ({val.pct}%)
                  </span>
                </div>
                <div className="h-2 rounded-full bg-slate-100 dark:bg-zinc-800 overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${Math.min(100, val.pct)}%` }}
                    transition={{ duration: 0.75, delay: idx * 0.06, ease: EASE_PREMIUM }}
                    className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-violet-500"
                  />
                </div>
              </div>
            ))}
          </div>
          {(evalData.suggestions || []).length > 0 && (
            <div className="mt-6 rounded-xl bg-amber-50 dark:bg-amber-500/10 border border-amber-200 dark:border-amber-500/30 p-4">
              <p className="text-xs font-bold text-amber-900 dark:text-amber-300 flex items-center gap-1.5 mb-2">
                <AlertTriangle className="h-4 w-4 text-amber-500" />
                Actionable Improvement Suggestions
              </p>
              <ul className="space-y-1 text-xs text-amber-800 dark:text-amber-200/90 list-disc list-inside">
                {evalData.suggestions.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      {/* Editable Extracted Profile */}
      <div className="card p-6 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-bold">Verify & Edit Extracted Information</h2>
            <p className="text-xs text-slate-500 dark:text-zinc-400">
              Saving recalculates your evaluation score and updates all career recommendations.
            </p>
          </div>
          <button disabled={saving} onClick={handleSaveProfile} className="btn-primary text-xs">
            <Save className="h-4 w-4" />
            {saving ? 'Saving...' : 'Save & Recalculate'}
          </button>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            ['full_name', 'Full Name'],
            ['email', 'Email'],
            ['phone', 'Phone'],
            ['location', 'Location'],
          ].map(([field, label]) => (
            <div key={field}>
              <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">
                {label}
                {(personal.needs_verification || []).includes(field) && (
                  <span className="ml-1.5 text-[10px] text-amber-500 font-semibold">(verify)</span>
                )}
              </label>
              <input
                type="text"
                className="input"
                value={personal[field] || ''}
                onChange={(e) =>
                  setProfile({
                    ...profile,
                    personal_info: { ...personal, [field]: e.target.value },
                  })
                }
              />
            </div>
          ))}
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-1">
            Professional Summary
          </label>
          <textarea
            rows={3}
            className="input"
            value={profile?.summary || ''}
            onChange={(e) => setProfile({ ...profile, summary: e.target.value })}
            placeholder="Add a concise summary highlighting your target role and technical focus..."
          />
        </div>

        <div>
          <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
            <label className="text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Extracted Technical Skills ({(profile?.skills || []).length})
            </label>
            <div className="flex items-center gap-2">
              <select
                className="input py-1.5 text-xs w-52"
                value={newSkillId}
                onChange={(e) => setNewSkillId(e.target.value)}
              >
                <option value="">+ Add canonical skill...</option>
                {taxonomy.map((s) => (
                  <option key={s.skill_id} value={s.skill_id}>
                    {s.skill_name} ({s.category})
                  </option>
                ))}
              </select>
              <button onClick={handleAddSkill} className="btn-secondary py-1.5 px-3 text-xs">
                <Plus className="h-3.5 w-3.5" /> Add
              </button>
            </div>
          </div>
          <div className="flex flex-wrap gap-2">
            {(profile?.skills || []).map((sk) => (
              <motion.span
                key={sk.skill_name}
                layout
                initial={{ opacity: 0, scale: 0.85 }}
                animate={{ opacity: 1, scale: 1 }}
                className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 dark:bg-indigo-500/15 dark:text-indigo-300 dark:border-indigo-500/30 px-3 py-1 text-xs font-medium"
              >
                {sk.skill_name}
                <button
                  onClick={() => handleRemoveSkill(sk.skill_name)}
                  className="text-indigo-400 hover:text-indigo-800 dark:hover:text-white"
                >
                  <X className="h-3 w-3" />
                </button>
              </motion.span>
            ))}
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
