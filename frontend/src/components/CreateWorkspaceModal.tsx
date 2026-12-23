import React, { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { apiRequest } from '../services/api';
import { Workspace } from '../types';

interface CreateWorkspaceModalProps {
  open: boolean;
  onClose: () => void;
  onCreated: (ws: Workspace) => void;
}

export const CreateWorkspaceModal: React.FC<CreateWorkspaceModalProps> = ({
  open,
  onClose,
  onCreated,
}) => {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && !saving) onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, saving, onClose]);

  if (!open) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSaving(true);
    try {
      const ws = await apiRequest<Workspace>('/workspaces', {
        method: 'POST',
        body: JSON.stringify({ name: name.trim(), description: description.trim() || undefined }),
      });
      setName('');
      setDescription('');
      onCreated(ws);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed creating workspace.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="create-ws-title"
      className="fixed inset-0 z-50 bg-warm-text/40 flex items-center justify-center p-4"
    >
      <div className="w-full max-w-md bg-warm-surface border border-warm-border rounded-xl p-6 shadow-lg space-y-4">
        <div className="flex justify-between items-center border-b border-warm-border pb-3">
          <h3 id="create-ws-title" className="text-sm font-bold text-warm-text">
            Create Workspace
          </h3>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            className="text-warm-muted hover:text-warm-text"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {error && (
          <div className="p-2.5 text-xs bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3 text-xs">
          <div>
            <label htmlFor="ws-name" className="block font-medium text-warm-text mb-1">
              Workspace Name
            </label>
            <input
              id="ws-name"
              type="text"
              required
              minLength={2}
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Legal Review Team"
              className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
            />
          </div>
          <div>
            <label htmlFor="ws-desc" className="block font-medium text-warm-text mb-1">
              Description
            </label>
            <textarea
              id="ws-desc"
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Optional workspace purpose"
              className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              disabled={saving}
              className="px-4 py-2 bg-warm-bg border border-warm-border rounded-md font-medium text-warm-text"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving || name.trim().length < 2}
              className="px-4 py-2 bg-olive text-white rounded-md font-medium hover:bg-olive-hover disabled:opacity-50"
            >
              {saving ? 'Creating...' : 'Create'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
