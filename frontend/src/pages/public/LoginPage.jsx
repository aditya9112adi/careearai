import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Sparkles, ArrowRight, Eye, EyeOff, CheckCircle2 } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { ThemeToggle } from '../../components/common/UI';
import { EASE_PREMIUM } from '../../components/motion/MotionPrimitives';

export default function LoginPage() {
  const { login } = useAuth();
  const { addToast } = useToast();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPw, setShowPw] = useState(false);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const user = await login(email, password);
      addToast(`Welcome back, ${user.full_name}!`, 'success');
      navigate(user.role === 'admin' ? '/admin' : '/dashboard');
    } catch (err) {
      setError(err.friendlyMessage || 'Invalid credentials.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-12 bg-[#fafafa] dark:bg-[#09090b] text-slate-900 dark:text-zinc-100">
      {/* Left ambient showcase */}
      <div className="hidden lg:flex lg:col-span-6 relative flex-col justify-between p-12 bg-gradient-to-br from-slate-950 via-indigo-950 to-violet-950 text-white overflow-hidden">
        <div className="pointer-events-none absolute -top-20 -left-20 h-96 w-96 rounded-full bg-indigo-500/25 blur-3xl animate-pulse-soft" />
        <div className="pointer-events-none absolute bottom-10 right-10 h-80 w-80 rounded-full bg-cyan-500/20 blur-3xl animate-pulse-soft" />

        <Link to="/" className="relative z-10 flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-xl bg-white/10 backdrop-blur border border-white/20 flex items-center justify-center">
            <Sparkles className="h-5 w-5 text-indigo-300" />
          </div>
          <span className="font-bold text-xl tracking-tight">CareerPath AI</span>
        </Link>

        <div className="relative z-10 max-w-md space-y-6">
          <h2 className="text-4xl font-extrabold leading-tight tracking-tight">
            Intelligent career clarity powered by your own resume.
          </h2>
          <p className="text-indigo-100/80 text-sm leading-relaxed">
            Sign in to review semantic career matches, inspect explainable skill-gap matrices, and track your personalized learning roadmap.
          </p>
          <div className="space-y-2.5 text-sm text-indigo-100/90">
            {['Instant PDF & DOCX evaluation', 'Required vs Preferred skill-gap matrix', 'Verified sequential learning links'].map((t) => (
              <div key={t} className="flex items-center gap-2.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                {t}
              </div>
            ))}
          </div>
        </div>

        <p className="relative z-10 text-xs text-indigo-200/60">
          Decision-support platform • Secure JWT authentication
        </p>
      </div>

      {/* Right form panel */}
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
          <div className="lg:hidden flex items-center gap-2.5 mb-8 justify-center">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white flex items-center justify-center">
              <Sparkles className="h-5 w-5" />
            </div>
            <span className="font-bold text-xl">CareerPath AI</span>
          </div>

          <h1 className="text-3xl font-bold tracking-tight">Welcome back</h1>
          <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1.5">
            Sign in to continue to your career workspace.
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
              <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1.5">
                Email Address
              </label>
              <input
                type="email"
                required
                className="input"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1.5">
                Password
              </label>
              <div className="relative">
                <input
                  type={showPw ? 'text' : 'password'}
                  required
                  className="input pr-10"
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <button
                  type="button"
                  onClick={() => setShowPw(!showPw)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-700 dark:hover:text-zinc-200"
                >
                  {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
            </div>

            <button type="submit" disabled={submitting} className="btn-primary w-full py-3 mt-2">
              {submitting ? 'Signing in...' : 'Sign In'} <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          <p className="text-sm text-slate-500 dark:text-zinc-400 text-center mt-6">
            New here?{' '}
            <Link to="/register" className="font-semibold text-indigo-600 dark:text-indigo-400 hover:underline">
              Create a candidate account
            </Link>
          </p>

          <div className="mt-6 rounded-xl border border-slate-200/80 dark:border-zinc-800 bg-slate-50/80 dark:bg-zinc-900/70 p-3.5 text-xs text-slate-500 dark:text-zinc-400">
            <p className="font-semibold text-slate-700 dark:text-zinc-200 mb-1">Admin Demo Credentials</p>
            <p>Email: <code className="text-slate-900 dark:text-zinc-200">admin@careerpath.ai</code></p>
            <p>Password: <code className="text-slate-900 dark:text-zinc-200">Admin@12345</code></p>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
