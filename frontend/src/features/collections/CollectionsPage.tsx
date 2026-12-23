import React, { useEffect, useState } from 'react';
import { FolderKanban, Plus, Trash2, AlertCircle } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { useAuth } from '../../store/AuthContext';
import { Collection } from '../../types';

export const CollectionsPage: React.FC = () => {
  const { activeWorkspace } = useAuth();
  const [collections, setCollections] = useState<Collection[]>([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [colorAccent, setColorAccent] = useState('#6F7650');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  const fetchCollections = async () => {
    setIsLoading(true);
    setError('');
    try {
      const data = await apiRequest<Collection[]>('/collections');
      setCollections(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed loading collections.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchCollections();
  }, [activeWorkspace?.id]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      await apiRequest('/collections', {
        method: 'POST',
        body: JSON.stringify({
          name: name.trim(),
          description: description.trim() || undefined,
          color_accent: colorAccent,
        }),
      });
      setIsModalOpen(false);
      setName('');
      setDescription('');
      fetchCollections();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed creating collection.');
    }
  };

  const handleDelete = async (id: string, colName: string) => {
    if (!window.confirm(`Delete collection "${colName}"? Documents will remain intact.`)) return;
    try {
      await apiRequest(`/collections/${id}`, { method: 'DELETE' });
      fetchCollections();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed deleting collection.');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex justify-between items-center border-b border-warm-border pb-4">
        <div>
          <h1 className="text-xl font-bold text-warm-text tracking-tight">Collections</h1>
          <p className="text-xs text-warm-muted mt-0.5">
            Group related documents for scoped search and AI Q&amp;A
          </p>
        </div>
        <button
          type="button"
          onClick={() => setIsModalOpen(true)}
          className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          <span>New Collection</span>
        </button>
      </div>

      {error && (
        <div role="alert" className="p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {isLoading ? (
        <div className="py-12 text-center text-xs text-warm-muted">Loading collections...</div>
      ) : collections.length === 0 ? (
        <div className="py-12 text-center text-xs text-warm-muted bg-warm-surface border border-dashed border-warm-border rounded-xl">
          No collections yet. Create one to organize workspace documents.
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {collections.map((col) => (
            <div key={col.id} className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-3">
              <div className="flex justify-between items-start gap-2">
                <div className="flex items-center gap-2.5 min-w-0">
                  <div
                    className="w-8 h-8 rounded-lg text-white flex items-center justify-center flex-shrink-0"
                    style={{ backgroundColor: col.color_accent || '#6F7650' }}
                  >
                    <FolderKanban className="w-4 h-4" />
                  </div>
                  <div className="min-w-0">
                    <h3 className="font-bold text-warm-text text-sm truncate">{col.name}</h3>
                    <p className="text-[11px] text-warm-muted">{col.document_count} documents</p>
                  </div>
                </div>
                <button
                  type="button"
                  aria-label={`Delete ${col.name}`}
                  onClick={() => handleDelete(col.id, col.name)}
                  className="p-1.5 text-warm-muted hover:text-status-danger rounded"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
              <p className="text-xs text-warm-muted leading-relaxed line-clamp-2">
                {col.description || 'No description provided.'}
              </p>
            </div>
          ))}
        </div>
      )}

      {isModalOpen && (
        <div role="dialog" aria-modal="true" className="fixed inset-0 bg-warm-text/40 flex items-center justify-center p-4 z-50">
          <div className="w-full max-w-md bg-warm-surface border border-warm-border rounded-xl p-6 shadow-lg space-y-4">
            <h3 className="text-sm font-bold text-warm-text">Create Collection</h3>
            <form onSubmit={handleCreate} className="space-y-4 text-xs">
              <input
                type="text"
                required
                aria-label="Collection name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Human Resources 2026"
                className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md text-warm-text"
              />
              <textarea
                aria-label="Collection description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Collection purpose and document scope"
                rows={3}
                className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md text-warm-text"
              />
              <div className="flex items-center gap-2">
                <span className="text-warm-muted">Accent:</span>
                {['#6F7650', '#A66A4C', '#5C6447', '#8C6239'].map((hex) => (
                  <button
                    key={hex}
                    type="button"
                    aria-label={`Color ${hex}`}
                    onClick={() => setColorAccent(hex)}
                    className={`w-6 h-6 rounded-full border-2 ${colorAccent === hex ? 'border-warm-text' : 'border-transparent'}`}
                    style={{ backgroundColor: hex }}
                  />
                ))}
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 bg-warm-bg border border-warm-border rounded-md">
                  Cancel
                </button>
                <button type="submit" className="px-4 py-2 bg-olive text-white rounded-md">
                  Create
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
