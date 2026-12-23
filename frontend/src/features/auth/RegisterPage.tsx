import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FileText, ArrowRight, AlertCircle, Eye, EyeOff } from 'lucide-react';
import { useAuth } from '../../store/AuthContext';
import { apiRequest } from '../../services/api';

export const RegisterPage: React.FC = () => {
  const navigate = useNavigate();
  const { registerUser, login } = useAuth();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [orgName, setOrgName] = useState('');
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);
    try {
      await registerUser({
        full_name: fullName.trim(),
        email: email.trim(),
        password,
        organization_name: orgName.trim(),
      });
      const tokens = await apiRequest<{ access_token: string; refresh_token: string }>(
        '/auth/login',
        { method: 'POST', body: JSON.stringify({ email: email.trim(), password }) }
      );
      await login(tokens.access_token, tokens.refresh_token);
      navigate('/app');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Registration failed. Please try again.');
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

        <h2 className="text-lg font-semibold text-warm-text mb-1">Create Workspace</h2>
        <p className="text-xs text-warm-muted mb-6">Register your organization and team</p>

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
            <label htmlFor="reg-name" className="block text-xs font-medium text-warm-text mb-1">
              Full Name
            </label>
            <input
              id="reg-name"
              type="text"
              autoComplete="name"
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
              placeholder="Jane Doe"
            />
          </div>

          <div>
            <label htmlFor="reg-org" className="block text-xs font-medium text-warm-text mb-1">
              Organization Name
            </label>
            <input
              id="reg-org"
              type="text"
              autoComplete="organization"
              required
              value={orgName}
              onChange={(e) => setOrgName(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
              placeholder="Acme Enterprises"
            />
          </div>

          <div>
            <label htmlFor="reg-email" className="block text-xs font-medium text-warm-text mb-1">
              Work Email
            </label>
            <input
              id="reg-email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
              placeholder="jane@acme.com"
            />
          </div>

          <div>
            <label htmlFor="reg-password" className="block text-xs font-medium text-warm-text mb-1">
              Password
            </label>
            <div className="relative">
              <input
                id="reg-password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="new-password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3 py-2 pr-9 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                placeholder="Minimum 8 characters"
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
            className="w-full py-2.5 bg-olive text-white rounded-md font-medium text-sm hover:bg-olive-hover transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <span>{isSubmitting ? 'Creating workspace...' : 'Register Workspace'}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </form>

        <div className="mt-6 pt-4 border-t border-warm-border text-center text-xs text-warm-muted">
          Already registered?{' '}
          <Link to="/login" className="text-olive font-medium hover:underline">
            Log In
          </Link>
        </div>
      </div>
    </div>
  );
};
