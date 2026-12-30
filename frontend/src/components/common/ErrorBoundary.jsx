import React from 'react';
import { AlertCircle } from 'lucide-react';

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center p-6 bg-slate-50 dark:bg-zinc-950 text-slate-900 dark:text-zinc-100">
          <div className="card max-w-md w-full p-8 text-center space-y-4">
            <div className="h-12 w-12 rounded-2xl bg-rose-500/15 text-rose-500 mx-auto flex items-center justify-center">
              <AlertCircle className="h-6 w-6" />
            </div>
            <h1 className="text-lg font-bold">Unexpected UI Error</h1>
            <p className="text-xs text-slate-500 dark:text-zinc-400">
              {this.state.error?.message || 'Something went wrong while rendering this view.'}
            </p>
            <button onClick={() => window.location.reload()} className="btn-primary text-xs">
              Reload Page
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
