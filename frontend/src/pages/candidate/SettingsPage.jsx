import React from 'react';
import { Moon, Sun, ShieldCheck, Sparkles, Lock } from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';
import { useAuth } from '../../context/AuthContext';
import { PageTransition } from '../../components/motion/MotionPrimitives';

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const { user } = useAuth();

  return (
    <PageTransition className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Workspace Settings</h1>
        <p className="text-sm text-slate-500 dark:text-zinc-400 mt-0.5">
          Customize your visual theme, motion preferences, and review AI privacy protections.
        </p>
      </div>

      {/* Theme Selection */}
      <div className="card p-6 space-y-4">
        <div className="flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-indigo-500" />
          <h2 className="text-base font-bold">Appearance Theme</h2>
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <button
            onClick={() => setTheme('light')}
            className={`rounded-2xl border p-4 text-left transition flex items-center gap-3.5 ${
              theme === 'light'
                ? 'border-indigo-500 bg-indigo-50/60 dark:bg-indigo-500/10 ring-2 ring-indigo-500/20'
                : 'border-slate-200 dark:border-zinc-800 hover:border-slate-300'
            }`}
          >
            <div className="h-10 w-10 rounded-xl bg-amber-100 text-amber-600 flex items-center justify-center shrink-0">
              <Sun className="h-5 w-5" />
            </div>
            <div>
              <p className="font-bold text-sm">Premium Light</p>
              <p className="text-xs text-slate-500 dark:text-zinc-400">Clean crisp SaaS surface</p>
            </div>
          </button>

          <button
            onClick={() => setTheme('dark')}
            className={`rounded-2xl border p-4 text-left transition flex items-center gap-3.5 ${
              theme === 'dark'
                ? 'border-indigo-500 bg-indigo-50/60 dark:bg-indigo-500/15 ring-2 ring-indigo-500/25'
                : 'border-slate-200 dark:border-zinc-800 hover:border-zinc-700'
            }`}
          >
            <div className="h-10 w-10 rounded-xl bg-zinc-800 text-indigo-400 flex items-center justify-center shrink-0">
              <Moon className="h-5 w-5" />
            </div>
            <div>
              <p className="font-bold text-sm">Premium Dark</p>
              <p className="text-xs text-slate-500 dark:text-zinc-400">Linear-style Obsidian dark UI</p>
            </div>
          </button>
        </div>
      </div>

      {/* Privacy & Ethical AI Safeguards */}
      <div className="card p-6 space-y-4">
        <div className="flex items-center gap-2">
          <ShieldCheck className="h-5 w-5 text-emerald-500" />
          <h2 className="text-base font-bold">Privacy, PII Protection & Ethical AI</h2>
        </div>
        <div className="space-y-3 text-sm text-slate-600 dark:text-zinc-400">
          <div className="rounded-xl border border-slate-200/80 dark:border-zinc-800 p-4 flex items-start gap-3">
            <Lock className="h-4 w-4 text-indigo-500 shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold text-slate-900 dark:text-white">Automatic PII Redaction</p>
              <p className="text-xs mt-1">
                Candidate names, email addresses, phone numbers, and personal URL handles are stripped before semantic embedding generation so role matching relies solely on technical merit.
              </p>
            </div>
          </div>
          <div className="rounded-xl border border-slate-200/80 dark:border-zinc-800 p-4">
            <p className="font-semibold text-slate-900 dark:text-white text-xs">Signed-in Account</p>
            <p className="text-xs mt-1">
              {user?.full_name} ({user?.email}) • Role: <span className="capitalize font-semibold">{user?.role}</span>
            </p>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
