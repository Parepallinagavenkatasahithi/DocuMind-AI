import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FileText, ArrowRight, AlertCircle, Eye, EyeOff } from 'lucide-react';
import { useAuth } from '../../store/AuthContext';
import { apiRequest } from '../../services/api';

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [email, setEmail] = useState('demo@documind.ai');
  const [password, setPassword] = useState('password123');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);
    try {
      const res = await apiRequest<{ access_token: string; refresh_token: string }>('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email: email.trim(), password }),
      });
      await login(res.access_token, res.refresh_token);
      navigate('/app');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed logging in. Please check credentials.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-warm-bg flex items-center justify-center p-6">
      <div className="w-full max-w-md bg-warm-surface border border-warm-border rounded-xl p-8 shadow-sm">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded-lg bg-olive text-white flex items-center justify-center font-bold">
            <FileText className="w-5 h-5" aria-hidden="true" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-warm-text">DocuMind AI</h1>
            <p className="text-xs text-warm-muted">Enterprise Document Intelligence</p>
          </div>
        </div>

        <h2 className="text-lg font-semibold text-warm-text mb-1">Welcome back</h2>
        <p className="text-xs text-warm-muted mb-6">Log in to access your grounded workspace</p>

        {error && (
          <div
            role="alert"
            className="mb-4 p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger text-xs rounded-md flex items-center gap-2"
          >
            <AlertCircle className="w-4 h-4 flex-shrink-0" aria-hidden="true" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="login-email" className="block text-xs font-medium text-warm-text mb-1">
              Work Email
            </label>
            <input
              id="login-email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
              placeholder="you@company.com"
            />
          </div>

          <div>
            <label htmlFor="login-password" className="block text-xs font-medium text-warm-text mb-1">
              Password
            </label>
            <div className="relative">
              <input
                id="login-password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3 py-2 pr-9 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                placeholder="••••••••"
              />
              <button
                type="button"
                aria-label={showPassword ? 'Hide password' : 'Show password'}
                onClick={() => setShowPassword((prev) => !prev)}
                className="absolute right-2.5 top-2.5 text-warm-muted hover:text-warm-text"
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full py-2.5 bg-olive text-white rounded-md font-medium text-sm hover:bg-olive-hover flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <span>{isSubmitting ? 'Authenticating...' : 'Log In'}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </form>

        <div className="mt-6 pt-4 border-t border-warm-border text-center text-xs text-warm-muted">
          Don&apos;t have an account?{' '}
          <Link to="/register" className="text-olive font-medium hover:underline">
            Register Organization
          </Link>
        </div>
      </div>
    </div>
  );
};
