import React from 'react';
import { motion } from 'framer-motion';
import { AlertCircle, Moon, Sun } from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';
import { AnimatedCounter } from '../motion/MotionPrimitives';

export function ThemeToggle({ className = '' }) {
  const { isDark, toggleTheme } = useTheme();
  return (
    <motion.button
      whileTap={{ scale: 0.92 }}
      onClick={toggleTheme}
      aria-label="Toggle color theme"
      className={`inline-flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-100 hover:text-slate-900 dark:border-zinc-800 dark:bg-zinc-900 dark:text-zinc-300 dark:hover:bg-zinc-800 dark:hover:text-white ${className}`}
      title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
    >
      {isDark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-indigo-600" />}
    </motion.button>
  );
}

export function PageLoader({ message = 'Loading data...' }) {
  return (
    <div className="space-y-5 animate-pulse">
      <div className="h-8 w-64 rounded-xl bg-slate-200/80 dark:bg-zinc-800" />
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="h-28 rounded-2xl bg-slate-200/70 dark:bg-zinc-800/70" />
        ))}
      </div>
      <div className="h-72 rounded-2xl bg-slate-200/60 dark:bg-zinc-800/60" />
      <p className="text-xs text-slate-400 dark:text-zinc-500">{message}</p>
    </div>
  );
}

export function ErrorBanner({ message, onRetry }) {
  return (
    <div className="card border-rose-200 bg-rose-50/70 dark:border-rose-500/30 dark:bg-rose-950/30 p-5 flex items-center justify-between gap-4">
      <div className="flex items-start gap-3">
        <AlertCircle className="h-5 w-5 text-rose-600 dark:text-rose-400 mt-0.5 shrink-0" />
        <div>
          <p className="text-sm font-semibold text-rose-900 dark:text-rose-200">Something went wrong</p>
          <p className="text-sm text-rose-700 dark:text-rose-300 mt-0.5">{message}</p>
        </div>
      </div>
      {onRetry && (
        <button onClick={onRetry} className="btn-secondary text-xs shrink-0">
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      className="card p-12 text-center flex flex-col items-center bg-grid-pattern"
    >
      {Icon && (
        <div className="h-14 w-14 rounded-2xl bg-gradient-to-br from-indigo-500/15 to-violet-500/15 border border-indigo-200/60 dark:border-indigo-500/30 text-indigo-600 dark:text-indigo-400 flex items-center justify-center mb-4 shadow-glow">
          <Icon className="h-7 w-7" />
        </div>
      )}
      <h3 className="text-lg font-bold text-slate-900 dark:text-white">{title}</h3>
      <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1.5 max-w-md">{description}</p>
      {action && <div className="mt-6">{action}</div>}
    </motion.div>
  );
}

export function StatCard({ label, value, numericValue, suffix = '', decimals = 0, subtitle, icon: Icon, accent = 'indigo' }) {
  const accentMap = {
    indigo: 'from-indigo-500/15 to-violet-500/10 text-indigo-600 dark:text-indigo-400 border-indigo-200/60 dark:border-indigo-500/20',
    emerald: 'from-emerald-500/15 to-teal-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-200/60 dark:border-emerald-500/20',
    amber: 'from-amber-500/15 to-orange-500/10 text-amber-600 dark:text-amber-400 border-amber-200/60 dark:border-amber-500/20',
    rose: 'from-rose-500/15 to-pink-500/10 text-rose-600 dark:text-rose-400 border-rose-200/60 dark:border-rose-500/20',
    sky: 'from-sky-500/15 to-cyan-500/10 text-sky-600 dark:text-cyan-400 border-sky-200/60 dark:border-cyan-500/20',
  };

  return (
    <motion.div
      whileHover={{ y: -3 }}
      transition={{ duration: 0.2 }}
      className="card-hover p-5 flex items-start justify-between gap-3 relative overflow-hidden group"
    >
      <div className="relative z-10">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
          {label}
        </p>
        <p className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white mt-1.5">
          {numericValue !== undefined ? (
            <AnimatedCounter value={numericValue} suffix={suffix} decimals={decimals} />
          ) : (
            value
          )}
        </p>
        {subtitle && <p className="text-xs text-slate-500 dark:text-zinc-400 mt-1">{subtitle}</p>}
      </div>
      {Icon && (
        <div
          className={`h-11 w-11 rounded-xl bg-gradient-to-br border flex items-center justify-center shrink-0 transition-transform duration-200 group-hover:scale-105 ${
            accentMap[accent] || accentMap.indigo
          }`}
        >
          <Icon className="h-5 w-5" />
        </div>
      )}
    </motion.div>
  );
}

export function GapBadge({ classification }) {
  if (classification === 'MATCHED') {
    return (
      <span className="badge bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-500/10 dark:text-emerald-300 dark:border-emerald-500/30">
        Matched
      </span>
    );
  }
  if (classification === 'PARTIALLY MATCHED') {
    return (
      <span className="badge bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-500/10 dark:text-amber-300 dark:border-amber-500/30">
        Partial
      </span>
    );
  }
  return (
    <span className="badge bg-rose-50 text-rose-700 border border-rose-200 dark:bg-rose-500/10 dark:text-rose-300 dark:border-rose-500/30">
      Missing
    </span>
  );
}
