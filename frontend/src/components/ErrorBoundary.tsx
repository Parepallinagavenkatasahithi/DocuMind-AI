import React from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: '' };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message || 'An unexpected error occurred.' };
  }

  componentDidCatch(error: Error) {
    console.error('DocuMind UI ErrorBoundary:', error);
  }

  render() {
    if (!this.state.hasError) return this.props.children;
    return (
      <div
        role="alert"
        className="min-h-screen bg-warm-bg flex items-center justify-center p-6 text-warm-text"
      >
        <div className="max-w-md w-full bg-warm-surface border border-warm-border rounded-xl p-6 space-y-4 shadow-sm">
          <div className="flex items-center gap-2 text-status-danger font-bold text-sm">
            <AlertTriangle className="w-5 h-5" />
            <span>Something went wrong</span>
          </div>
          <p className="text-xs text-warm-muted leading-relaxed">{this.state.message}</p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium inline-flex items-center gap-2 hover:bg-olive-hover"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Reload workspace</span>
          </button>
        </div>
      </div>
    );
  }
}
