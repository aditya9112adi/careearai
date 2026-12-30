import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import Lenis from 'lenis';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import {
  Sparkles,
  ArrowRight,
  Upload,
  Compass,
  GitCompare,
  GraduationCap,
  FileSearch,
  ShieldCheck,
  CheckCircle2,
  Cpu,
  Layers,
  TrendingUp,
  BarChart3,
  Lock,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { ThemeToggle } from '../../components/common/UI';
import NeuralMeshBackground from '../../components/motion/NeuralMeshBackground';
import { AnimatedCounter, EASE_PREMIUM, FadeUp, SpotlightCard } from '../../components/motion/MotionPrimitives';

gsap.registerPlugin(ScrollTrigger);

const capabilities = [
  {
    icon: FileSearch,
    title: 'Spatial Multi-Column Parsing',
    desc: 'Layout-aware pdfplumber bounding-box sorting and python-docx XML traversal extract dual-column resumes without scrambling reading order.',
    accent: 'from-indigo-500 to-violet-500',
  },
  {
    icon: Compass,
    title: 'Semantic Vector Matching',
    desc: 'L2-normalized embeddings rank curated IT roles with cosine similarity — benchmarked side-by-side against Keyword, TF-IDF, and Okapi BM25.',
    accent: 'from-violet-500 to-cyan-500',
  },
  {
    icon: GitCompare,
    title: 'PriorityScore Skill-Gap Matrix',
    desc: 'Classifies Required & Preferred skills into Matched, Partially Matched, or Missing weighted by market prevalence and deficit severity.',
    accent: 'from-emerald-500 to-teal-500',
  },
  {
    icon: GraduationCap,
    title: 'Sequential Re-Education',
    desc: 'Converts missing foundational & required competencies into ordered learning roadmaps linked to verified official docs and courses.',
    accent: 'from-amber-500 to-orange-500',
  },
  {
    icon: Cpu,
    title: 'SHAP / LIME & Rule Explainability',
    desc: 'Leave-one-out vector perturbations and local linear surrogates explain exactly which skills and projects drove each career score.',
    accent: 'from-sky-500 to-indigo-500',
  },
  {
    icon: Lock,
    title: 'PII Redaction & Zero-Drift Audit',
    desc: 'Strips names, emails, phones, and social slugs pre-embedding, verified via live Counterfactual PII Invariance testing.',
    accent: 'from-rose-500 to-violet-500',
  },
];

const steps = [
  ['01', 'Upload & Validate', 'PDF/DOCX magic-byte signature, MIME, SHA-256 checksum, and scanned-PDF OCR detection.'],
  ['02', 'Extract & Normalize', 'Preserves C++, C#, .NET, Node.js while mapping aliases (sklearn, tf2, pg) across 3 taxonomy tiers.'],
  ['03', 'Evaluate & Benchmark', 'Weighted 7-section resume score plus Semantic vs Keyword / TF-IDF / BM25 ablation comparison.'],
  ['04', 'Match & Re-Educate', 'PriorityScore-sorted roadmaps with verified links and iterative version-to-version re-analysis.'],
];

export default function LandingPage() {
  const { user } = useAuth();
  const [mouse, setMouse] = useState({ x: 50, y: 30 });
  const rootRef = useRef(null);

  useEffect(() => {
    const lenis = new Lenis({ duration: 1.05, smoothWheel: true });
    let rafId;
    const raf = (time) => {
      lenis.raf(time);
      rafId = requestAnimationFrame(raf);
    };
    rafId = requestAnimationFrame(raf);

    const prefersReduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    const ctx = gsap.context(() => {
      if (prefersReduced) return;
      gsap.from('.gsap-step-card', {
        y: 30,
        opacity: 0,
        duration: 0.65,
        stagger: 0.1,
        ease: 'power3.out',
        scrollTrigger: {
          trigger: '.gsap-steps-grid',
          start: 'top 82%',
          once: true,
        },
      });
      gsap.from('.gsap-stat-block', {
        scale: 0.94,
        y: 24,
        opacity: 0,
        duration: 0.6,
        stagger: 0.08,
        ease: 'power2.out',
        scrollTrigger: {
          trigger: '.gsap-stats-band',
          start: 'top 85%',
          once: true,
        },
      });
    }, rootRef);

    return () => {
      cancelAnimationFrame(rafId);
      lenis.destroy();
      ctx.revert();
    };
  }, []);

  const handleMouseMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    setMouse({
      x: ((e.clientX - rect.left) / rect.width) * 100,
      y: ((e.clientY - rect.top) / rect.height) * 100,
    });
  };

  return (
    <div ref={rootRef} className="min-h-screen bg-[#fafafa] dark:bg-[#09090b] text-slate-900 dark:text-zinc-100 overflow-x-hidden">
      {/* Header */}
      <header className="sticky top-0 z-30 glass border-b border-slate-200/60 dark:border-zinc-800/60">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white flex items-center justify-center shadow-sm shadow-indigo-500/30">
              <Sparkles className="h-4.5 w-4.5" />
            </div>
            <span className="font-bold text-lg tracking-tight">CareerPath AI</span>
          </Link>
          <div className="hidden md:flex items-center gap-7 text-sm font-medium text-slate-600 dark:text-zinc-400">
            <a href="#how-it-works" className="hover:text-indigo-600 dark:hover:text-white transition">How It Works</a>
            <a href="#capabilities" className="hover:text-indigo-600 dark:hover:text-white transition">AI Capabilities</a>
            <a href="#architecture" className="hover:text-indigo-600 dark:hover:text-white transition">Three-Lane Engine</a>
          </div>
          <div className="flex items-center gap-2.5">
            <ThemeToggle />
            {user ? (
              <Link to={user.role === 'admin' ? '/admin' : '/dashboard'} className="btn-primary text-xs py-2 px-4">
                Dashboard <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn-secondary text-xs py-2 px-3.5 hidden sm:inline-flex">
                  Sign In
                </Link>
                <Link to="/register" className="btn-primary text-xs py-2 px-4">
                  Get Started <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section with Interactive Neural Mesh Canvas */}
      <section
        onMouseMove={handleMouseMove}
        className="relative bg-grid-pattern pt-20 pb-24 lg:pt-28 lg:pb-32 overflow-hidden"
      >
        <NeuralMeshBackground />

        <div
          className="pointer-events-none absolute inset-0 transition-opacity duration-500"
          style={{
            background: `radial-gradient(640px circle at ${mouse.x}% ${mouse.y}%, rgba(99, 102, 241, 0.18), transparent 60%)`,
          }}
        />
        <div className="pointer-events-none absolute -top-24 left-1/4 h-96 w-96 rounded-full bg-indigo-500/20 blur-3xl animate-pulse-soft" />
        <div className="pointer-events-none absolute top-32 right-10 h-80 w-80 rounded-full bg-violet-500/20 blur-3xl animate-pulse-soft" style={{ animationDelay: '2s' }} />

        <div className="relative z-10 max-w-7xl mx-auto px-6 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7">
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.45, ease: EASE_PREMIUM }}
              className="inline-flex items-center gap-2 rounded-full border border-indigo-200/80 bg-white/85 dark:border-indigo-500/30 dark:bg-indigo-500/10 px-3.5 py-1.5 text-xs font-semibold text-indigo-700 dark:text-indigo-300 backdrop-blur-sm mb-6 shadow-sm"
            >
              <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
              Explainable Resume-Based Re-Education Platform
            </motion.div>

            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.55, delay: 0.08, ease: EASE_PREMIUM }}
              className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-[1.07]"
            >
              Your Resume.{' '}
              <span className="text-gradient">Your Potential.</span>
              <br />
              Your Next Career.
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.16, ease: EASE_PREMIUM }}
              className="mt-6 text-lg text-slate-600 dark:text-zinc-400 max-w-xl leading-relaxed"
            >
              Discover your career opportunities, identify missing skills, and build a personalized
              learning roadmap powered by transparent semantic AI, SHAP/LIME attributions, and real skill-gap analysis.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.24, ease: EASE_PREMIUM }}
              className="mt-9 flex flex-wrap items-center gap-3.5"
            >
              <Link to={user ? '/upload' : '/register'} className="btn-primary px-6 py-3.5 text-sm shadow-glow">
                <Upload className="h-4 w-4" />
                Upload Resume Free
              </Link>
              <Link to={user ? '/recommendations' : '/login'} className="btn-secondary px-6 py-3.5 text-sm">
                <Compass className="h-4 w-4" />
                Explore Careers
              </Link>
            </motion.div>

            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.36 }}
              className="mt-8 flex flex-wrap gap-x-6 gap-y-2 text-xs font-medium text-slate-500 dark:text-zinc-400"
            >
              {[
                'Spatial PDF & DOCX Parsing',
                'Semantic vs BM25 Benchmark',
                'PII Zero-Drift Verified',
                'MongoDB Atlas Synced',
              ].map((t) => (
                <span key={t} className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" />
                  {t}
                </span>
              ))}
            </motion.div>
          </div>

          {/* Interactive floating AI preview */}
          <motion.div
            initial={{ opacity: 0, scale: 0.94, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ duration: 0.65, delay: 0.18, ease: EASE_PREMIUM }}
            className="lg:col-span-5 relative"
          >
            <div className="relative rounded-3xl border border-slate-200/80 dark:border-zinc-800 bg-white/85 dark:bg-zinc-900/85 backdrop-blur-xl p-6 shadow-2xl shadow-indigo-500/15 animate-float">
              <div className="flex items-center justify-between mb-5">
                <div className="flex items-center gap-2">
                  <span className="h-2.5 w-2.5 rounded-full bg-emerald-500 animate-pulse" />
                  <span className="text-xs font-semibold text-slate-700 dark:text-zinc-300">Three-Lane AI Architecture</span>
                </div>
                <span className="badge bg-indigo-50 text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300">Live Engine</span>
              </div>

              <div className="space-y-3">
                {[
                  { icon: Layers, label: 'Canonical Skill Taxonomy', val: '72 Skills · 3 Tiers', color: 'text-indigo-500' },
                  { icon: Compass, label: 'Curated IT Career Roles', val: '15 Roles Indexed', color: 'text-violet-500' },
                  { icon: BarChart3, label: 'Retrieval Paradigms', val: 'Semantic · TF-IDF · BM25', color: 'text-cyan-500' },
                  { icon: GraduationCap, label: 'Verified Resources', val: '57 Official Docs', color: 'text-emerald-500' },
                  { icon: TrendingUp, label: 'XAI Attributions', val: 'SHAP · LIME · Rules', color: 'text-amber-500' },
                ].map(({ icon: Icon, label, val, color }) => (
                  <div
                    key={label}
                    className="flex items-center justify-between rounded-2xl border border-slate-200/70 dark:border-zinc-800 bg-slate-50/85 dark:bg-zinc-950/70 px-4 py-3"
                  >
                    <span className="flex items-center gap-3 text-sm font-medium text-slate-700 dark:text-zinc-200">
                      <Icon className={`h-4 w-4 ${color}`} />
                      {label}
                    </span>
                    <span className="text-xs font-bold text-slate-900 dark:text-white">{val}</span>
                  </div>
                ))}
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Platform Architecture Stats Band */}
      <section className="max-w-7xl mx-auto px-6 -mt-6 relative z-20">
        <div className="gsap-stats-band grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { num: 72, suffix: '+', label: 'Canonical Skills', sub: '3 Taxonomy Categories' },
            { num: 15, suffix: '', label: 'IT Career Benchmarks', sub: 'Required & Preferred Weights' },
            { num: 57, suffix: '+', label: 'Verified Resources', sub: 'Official Docs & Courses' },
            { num: 4, suffix: '', label: 'Matching Paradigms', sub: 'Semantic, TF-IDF, BM25, KW' },
          ].map((item) => (
            <div key={item.label} className="gsap-stat-block card p-5 text-center backdrop-blur-md">
              <p className="text-3xl font-extrabold text-gradient">
                <AnimatedCounter value={item.num} suffix={item.suffix} />
              </p>
              <p className="text-sm font-bold mt-1">{item.label}</p>
              <p className="text-[11px] text-slate-500 dark:text-zinc-400 mt-0.5">{item.sub}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works (GSAP ScrollTrigger Stagger) */}
      <section id="how-it-works" className="max-w-7xl mx-auto px-6 py-24">
        <FadeUp className="text-center max-w-2xl mx-auto mb-14">
          <span className="text-xs font-bold uppercase tracking-widest text-indigo-600 dark:text-indigo-400">
            How It Works
          </span>
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight mt-2">
            From Raw Resume to Career Clarity
          </h2>
          <p className="text-slate-600 dark:text-zinc-400 mt-3">
            A transparent four-stage workflow designed for verifiable upskilling and career mobility.
          </p>
        </FadeUp>
        <div className="gsap-steps-grid grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {steps.map(([num, title, desc]) => (
            <SpotlightCard key={num} className="gsap-step-card p-6 h-full">
              <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-xs font-bold text-white shadow-sm mb-4">
                {num}
              </span>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">{title}</h3>
              <p className="text-sm text-slate-600 dark:text-zinc-400 mt-2 leading-relaxed">{desc}</p>
            </SpotlightCard>
          ))}
        </div>
      </section>

      {/* AI Capabilities */}
      <section id="capabilities" className="max-w-7xl mx-auto px-6 py-16">
        <FadeUp className="text-center max-w-2xl mx-auto mb-14">
          <span className="text-xs font-bold uppercase tracking-widest text-indigo-600 dark:text-indigo-400">
            AI Capabilities
          </span>
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight mt-2">
            Full-Stack Explainable Career Intelligence
          </h2>
        </FadeUp>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {capabilities.map(({ icon: Icon, title, desc, accent }, idx) => (
            <FadeUp key={title} delay={idx * 0.04}>
              <SpotlightCard className="p-6 h-full group">
                <div
                  className={`h-11 w-11 rounded-xl bg-gradient-to-br ${accent} text-white flex items-center justify-center mb-4 shadow-sm transition-transform duration-200 group-hover:scale-110`}
                >
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">{title}</h3>
                <p className="text-sm text-slate-600 dark:text-zinc-400 mt-2 leading-relaxed">{desc}</p>
              </SpotlightCard>
            </FadeUp>
          ))}
        </div>
      </section>

      {/* Three-Lane Architecture Highlight */}
      <section id="architecture" className="max-w-7xl mx-auto px-6 py-20">
        <FadeUp>
          <div className="card p-8 lg:p-12 bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white border-indigo-500/20 overflow-hidden relative">
            <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-indigo-500/25 blur-3xl" />
            <div className="relative grid lg:grid-cols-12 gap-8 items-center">
              <div className="lg:col-span-7">
                <span className="badge bg-indigo-500/20 text-indigo-300 border border-indigo-400/30 mb-4">
                  Three-Lane Decision-Support Engine
                </span>
                <h2 className="text-3xl font-bold tracking-tight">
                  Know Exactly What You Have — and What to Learn Next
                </h2>
                <p className="text-slate-300 mt-3 max-w-xl leading-relaxed">
                  Candidate Lane (parsing + PII redaction) meets Job-Market Lane (Required/Preferred weights) inside our Analysis Engine to produce PriorityScore-sorted re-education plans.
                </p>
                <div className="mt-6 flex flex-wrap gap-2.5">
                  <span className="badge bg-emerald-500/20 text-emerald-300 border border-emerald-400/30 px-3 py-1">Matched • Direct Evidence</span>
                  <span className="badge bg-amber-500/20 text-amber-300 border border-amber-400/30 px-3 py-1">Partial • Transferable</span>
                  <span className="badge bg-rose-500/20 text-rose-300 border border-rose-400/30 px-3 py-1">Missing • Priority Gap</span>
                </div>
              </div>
              <div className="lg:col-span-5 flex justify-start lg:justify-end">
                <Link to={user ? '/upload' : '/register'} className="btn-primary px-7 py-3.5 text-sm shadow-glow">
                  Start Your Analysis <ArrowRight className="h-4 w-4" />
                </Link>
              </div>
            </div>
          </div>
        </FadeUp>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200/80 dark:border-zinc-800/80 py-10 mt-6">
        <div className="max-w-7xl mx-auto px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500 dark:text-zinc-500">
          <div className="flex items-center gap-2 font-semibold text-slate-700 dark:text-zinc-300">
            <Sparkles className="h-4 w-4 text-indigo-500" />
            CareerPath AI
          </div>
          <p>Efficient Resume-Based Re-Education for Career Recommendation in Rapidly Evolving Job Market</p>
        </div>
      </footer>
    </div>
  );
}
