import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, FileText, CheckCircle2, AlertTriangle, ShieldCheck, Loader2, Sparkles } from 'lucide-react';
import { resumeAPI } from '../../services/api';
import { PageTransition } from '../../components/motion/MotionPrimitives';
import { useToast } from '../../context/ToastContext';

const PIPELINE_STEPS = [
  'Uploading & validating file signature',
  'Extracting document text content',
  'Identifying & normalizing technical skills',
  'Evaluating 7-section resume completeness',
  'Generating semantic career recommendations',
];

export default function UploadResumePage() {
  const navigate = useNavigate();
  const { addToast } = useToast();
  const [file, setFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!uploading) return;
    const timer = setInterval(() => {
      setActiveStep((prev) => (prev < PIPELINE_STEPS.length - 1 ? prev + 1 : prev));
    }, 650);
    return () => clearInterval(timer);
  }, [uploading]);

  const pickFile = (selected) => {
    setError('');
    setResult(null);
    if (!selected) return;
    const lower = selected.name.toLowerCase();
    if (!lower.endsWith('.pdf') && !lower.endsWith('.docx')) {
      setError('Only .pdf and .docx resume files are supported.');
      return;
    }
    if (selected.size > 10 * 1024 * 1024) {
      setError('File exceeds the 10 MB maximum limit.');
      return;
    }
    setFile(selected);
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setActiveStep(0);
    setError('');
    try {
      const res = await resumeAPI.upload(file);
      setActiveStep(PIPELINE_STEPS.length);
      setResult(res.data);
      if (res.data.ocr_required) {
        addToast('Scanned PDF detected: OCR is required for automated analysis.', 'info');
      } else {
        addToast('Resume parsed, evaluated, and matched with careers!', 'success');
      }
    } catch (err) {
      setError(err.friendlyMessage + (err.remediation ? ` ${err.remediation}` : ''));
    } finally {
      setUploading(false);
    }
  };

  return (
    <PageTransition className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Upload Resume for AI Analysis</h1>
        <p className="text-sm text-slate-500 dark:text-zinc-400 mt-1">
          Submit a PDF or DOCX resume. We validate file signatures, extract canonical technical skills,
          evaluate completeness, and match you to relevant IT career roles.
        </p>
      </div>

      <motion.div
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragActive(false);
          pickFile(e.dataTransfer.files?.[0]);
        }}
        animate={{ scale: dragActive ? 1.01 : 1 }}
        className={`card relative border-2 border-dashed p-10 text-center overflow-hidden transition-all ${
          dragActive
            ? 'border-indigo-500 bg-indigo-50/50 dark:bg-indigo-500/10 shadow-glow'
            : 'border-slate-300 dark:border-zinc-700 hover:border-indigo-400 dark:hover:border-indigo-500/60'
        }`}
      >
        <div className="pointer-events-none absolute -top-20 left-1/2 -translate-x-1/2 h-48 w-96 rounded-full bg-indigo-500/10 blur-3xl" />

        <motion.div
          animate={uploading ? { y: [0, -4, 0] } : {}}
          transition={{ repeat: Infinity, duration: 1.5 }}
          className="relative z-10 h-16 w-16 rounded-2xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white mx-auto flex items-center justify-center mb-5 shadow-glow"
        >
          {uploading ? <Sparkles className="h-7 w-7 animate-pulse" /> : <Upload className="h-7 w-7" />}
        </motion.div>

        <h2 className="relative z-10 text-lg font-bold">Drag & drop your resume here</h2>
        <p className="relative z-10 text-sm text-slate-500 dark:text-zinc-400 mt-1">PDF or DOCX • Max size 10 MB</p>

        <label className="relative z-10 btn-secondary mt-5 cursor-pointer">
          Choose File
          <input
            type="file"
            accept=".pdf,.docx"
            className="hidden"
            onChange={(e) => pickFile(e.target.files?.[0])}
          />
        </label>

        <AnimatePresence>
          {file && (
            <motion.div
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="relative z-10 mt-6 flex items-center justify-center gap-3 rounded-xl bg-slate-50 dark:bg-zinc-950/60 border border-slate-200 dark:border-zinc-800 px-4 py-3 text-sm"
            >
              <FileText className="h-5 w-5 text-indigo-500" />
              <span className="font-semibold">{file.name}</span>
              <span className="text-xs text-slate-400">({(file.size / 1024).toFixed(1)} KB)</span>
            </motion.div>
          )}
        </AnimatePresence>

        {error && (
          <div className="relative z-10 mt-5 rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-200 dark:border-rose-500/30 px-4 py-3 text-sm text-rose-700 dark:text-rose-300 text-left">
            {error}
          </div>
        )}

        <div className="relative z-10 mt-6">
          <button
            disabled={!file || uploading}
            onClick={handleUpload}
            className="btn-primary px-8 py-3"
          >
            {uploading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" /> Processing...
              </>
            ) : (
              'Analyze Resume'
            )}
          </button>
        </div>

        <div className="relative z-10 mt-6 flex items-center justify-center gap-2 text-xs text-slate-400 dark:text-zinc-500">
          <ShieldCheck className="h-4 w-4 text-emerald-500" />
          PII minimized before semantic embedding • Private to your account
        </div>
      </motion.div>

      {/* Honest step-based processing status */}
      <AnimatePresence>
        {(uploading || result) && (
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            className="card p-6 space-y-3"
          >
            <p className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-zinc-400 mb-2">
              {uploading ? 'Processing with backend pipeline...' : 'Pipeline Summary'}
            </p>
            <div className="space-y-2.5">
              {PIPELINE_STEPS.map((label, idx) => {
                const done = result ? !result.ocr_required || idx < 2 : idx < activeStep;
                const current = uploading && idx === activeStep;
                return (
                  <div key={label} className="flex items-center gap-3 text-sm">
                    {done ? (
                      <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0" />
                    ) : current ? (
                      <Loader2 className="h-4 w-4 text-indigo-500 animate-spin shrink-0" />
                    ) : (
                      <span className="h-4 w-4 rounded-full border-2 border-slate-300 dark:border-zinc-700 shrink-0" />
                    )}
                    <span
                      className={
                        done
                          ? 'text-slate-900 dark:text-white font-medium'
                          : current
                          ? 'text-indigo-600 dark:text-indigo-400 font-semibold'
                          : 'text-slate-400 dark:text-zinc-500'
                      }
                    >
                      {label}
                    </span>
                  </div>
                );
              })}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {result && (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className="card p-6 space-y-4"
        >
          {result.ocr_required ? (
            <div className="flex items-start gap-3 text-amber-800 dark:text-amber-200 bg-amber-50 dark:bg-amber-500/10 border border-amber-200 dark:border-amber-500/30 rounded-xl p-4">
              <AlertTriangle className="h-5 w-5 shrink-0 mt-0.5 text-amber-500" />
              <div>
                <p className="font-semibold text-sm">OCR Required (Scanned PDF Detected)</p>
                <p className="text-xs mt-1">
                  No selectable text was found in this document. Please upload a text-based PDF or DOCX export.
                </p>
              </div>
            </div>
          ) : (
            <div className="flex items-start gap-3 text-emerald-800 dark:text-emerald-200 bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-200 dark:border-emerald-500/30 rounded-xl p-4">
              <CheckCircle2 className="h-5 w-5 shrink-0 mt-0.5 text-emerald-500" />
              <div>
                <p className="font-semibold text-sm">Analysis complete! (Version {result.version_number})</p>
                <p className="text-xs mt-1">
                  Completeness Score: <b>{result.eval_score}/100</b> • Skills Detected:{' '}
                  <b>{result.structured_profile?.skills?.length || 0}</b> • Method:{' '}
                  <code className="bg-emerald-100 dark:bg-emerald-900/50 px-1.5 py-0.5 rounded">{result.extraction_method}</code>
                </p>
              </div>
            </div>
          )}

          <div className="flex flex-wrap gap-3">
            <button onClick={() => navigate('/evaluation')} className="btn-secondary">
              Review Extracted Details
            </button>
            {!result.ocr_required && (
              <button onClick={() => navigate('/recommendations')} className="btn-primary">
                Explore Career Matches
              </button>
            )}
          </div>
        </motion.div>
      )}
    </PageTransition>
  );
}
