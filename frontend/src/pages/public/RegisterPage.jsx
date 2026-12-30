import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Sparkles, ArrowRight, CheckCircle2 } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { ThemeToggle } from '../../components/common/UI';
import { EASE_PREMIUM } from '../../components/motion/MotionPrimitives';

export default function RegisterPage() {
  const { register } = useAuth();
  const { addToast } = useToast();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    headline: '',
    location: '',
  });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await register(form);
      addToast('Account created! Upload your first resume to begin.', 'success');
      navigate('/upload');
    } catch (err) {
      setError(err.friendlyMessage || 'Could not create account.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-12 bg-[#fafafa] dark:bg-[#09090b] text-slate-900 dark:text-zinc-100">
      <div className="hidden lg:flex lg:col-span-6 relative flex-col justify-between p-12 bg-gradient-to-br from-slate-950 via-violet-950 to-indigo-950 text-white overflow-hidden">
        <div className="pointer-events-none absolute -top-20 right-0 h-96 w-96 rounded-full bg-violet-500/25 blur-3xl animate-pulse-soft" />
        <div className="pointer-events-none absolute bottom-10 left-10 h-80 w-80 rounded-full bg-indigo-500/20 blur-3xl animate-pulse-soft" />

        <Link to="/" className="relative z-10 flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-xl bg-white/10 backdrop-blur border border-white/20 flex items-center justify-center">
            <Sparkles className="h-5 w-5 text-indigo-300" />
          </div>
          <span className="font-bold text-xl tracking-tight">CareerPath AI</span>
        </Link>

        <div className="relative z-10 max-w-md space-y-5">
          <h2 className="text-4xl font-extrabold leading-tight tracking-tight">
            Build your next role step by step.
          </h2>
          <p className="text-indigo-100/80 text-sm leading-relaxed">
            Create your free workspace to upload resumes, track skill acquisition across versions, and follow a personalized learning plan.
          </p>
          <div className="space-y-2.5 text-sm text-indigo-100/90">
            {['Private encrypted resume storage', 'Explainable role readiness breakdown', 'Downloadable PDF career advisory report'].map((t) => (
              <div key={t} className="flex items-center gap-2.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                {t}
              </div>
            ))}
          </div>
        </div>

        <p className="relative z-10 text-xs text-indigo-200/60">
          CareerPath AI • MongoDB Atlas & Semantic NLP
        </p>
      </div>

      <div className="lg:col-span-6 flex flex-col items-center justify-center p-6 sm:p-10 relative">
        <div className="absolute top-6 right-6">
          <ThemeToggle />
        </div>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, ease: EASE_PREMIUM }}
          className="w-full max-w-md"
        >
          <h1 className="text-3xl font-bold tracking-tight">Create your account</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1.5">
            Start analyzing your resume and closing target skill gaps.
          </p>

          {error && (
            <motion.div
              initial={{ opacity: 0, y: -6 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-5 rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-200 dark:border-rose-500/30 px-4 py-3 text-sm text-rose-700 dark:text-rose-300"
            >
              {error}
            </motion.div>
          )}

          <form onSubmit={handleSubmit} className="mt-7 space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1.5">Full Name</label>
              <input
                type="text"
                required
                minLength={2}
                className="input"
                placeholder="Aarav Sharma"
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1.5">Email Address</label>
              <input
                type="email"
                required
                className="input"
                placeholder="aarav@example.com"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1.5">
                Password <span className="text-slate-400 dark:text-zinc-500 font-normal">(min 8 chars)</span>
              </label>
              <input
                type="password"
                required
                minLength={8}
                className="input"
                placeholder="Create a strong password"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1.5">Headline</label>
                <input
                  type="text"
                  className="input"
                  placeholder="CS Graduate"
                  value={form.headline}
                  onChange={(e) => setForm({ ...form, headline: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1.5">Location</label>
                <input
                  type="text"
                  className="input"
                  placeholder="Bengaluru, IN"
                  value={form.location}
                  onChange={(e) => setForm({ ...form, location: e.target.value })}
                />
              </div>
            </div>

            <button type="submit" disabled={submitting} className="btn-primary w-full py-3 mt-2">
              {submitting ? 'Creating account...' : 'Create Account'} <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          <p className="text-sm text-slate-500 dark:text-zinc-400 text-center mt-6">
            Already have an account?{' '}
            <Link to="/login" className="font-semibold text-indigo-600 dark:text-indigo-400 hover:underline">
              Sign in
            </Link>
          </p>
        </motion.div>
      </div>
    </div>
  );
}
