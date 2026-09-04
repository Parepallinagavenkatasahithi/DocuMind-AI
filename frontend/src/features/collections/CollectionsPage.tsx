import React, { useEffect, useState } from 'react';
import { FolderKanban, Plus, FileText, Trash2, ArrowRight } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { Collection } from '../../types';

export const CollectionsPage: React.FC = () => {
  const [collections, setCollections] = useState<Collection[]>([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');

  const fetchCollections = async () => {
    try {
      const data = await apiRequest<Collection[]>('/collections');
      setCollections(data);
    } catch (err) {
      console.error('Failed fetching collections:', err);
    }
  };

  useEffect(() => {
    fetchCollections();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiRequest('/collections', {
        method: 'POST',
        body: JSON.stringify({ name, description }),
      });
      setIsModalOpen(false);
      setName('');
      setDescription('');
      fetchCollections();
    } catch (err: any) {
      alert(err.message || 'Failed creating collection.');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex justify-between items-center border-b border-warm-border pb-4">
        <div>
          <h1 className="text-xl font-bold text-warm-text tracking-tight">Collections</h1>
          <p className="text-xs text-warm-muted mt-0.5">Group related documents into permissioned folders for targeted search</p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover transition-colors flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          <span>New Collection</span>
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {collections.map((col) => (
          <div key={col.id} className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-3">
            <div className="flex justify-between items-start">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-lg bg-olive-light text-olive flex items-center justify-center font-bold">
                  <FolderKanban className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="font-bold text-warm-text text-sm">{col.name}</h3>
                  <p className="text-[11px] text-warm-muted">{col.document_count} documents</p>
                </div>
              </div>
            </div>

            <p className="text-xs text-warm-muted leading-relaxed line-clamp-2">
              {col.description || 'No description provided.'}
            </p>
          </div>
        ))}
      </div>

      {isModalOpen && (
        <div className="fixed inset-0 bg-warm-text/40 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="w-full max-w-md bg-warm-surface border border-warm-border rounded-xl p-6 shadow-lg space-y-4">
            <h3 className="text-sm font-bold text-warm-text">Create Collection</h3>
            <form onSubmit={handleCreate} className="space-y-4 text-xs">
              <div>
                <label className="block font-medium text-warm-text mb-1">Collection Name</label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Human Resources 2026"
                  className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                />
              </div>

              <div>
                <label className="block font-medium text-warm-text mb-1">Description</label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Collection purpose and document scope"
                  rows={3}
                  className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setIsModalOpen(false)}
                  className="px-4 py-2 bg-warm-bg border border-warm-border rounded-md font-medium text-warm-text"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-olive text-white rounded-md font-medium hover:bg-olive-hover"
                >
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
