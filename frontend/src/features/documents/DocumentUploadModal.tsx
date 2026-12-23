import React, { useState } from 'react';
import { Upload, X, AlertCircle } from 'lucide-react';
import { DocumentCategory } from '../../types';

interface DocumentUploadModalProps {
  open: boolean;
  onClose: () => void;
  onUpload: (file: File, title: string, category: DocumentCategory) => Promise<void>;
}

const ACCEPTED_EXTS = ['.pdf', '.docx', '.txt', '.xlsx', '.csv'];

export const DocumentUploadModal: React.FC<DocumentUploadModalProps> = ({
  open,
  onClose,
  onUpload,
}) => {
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [category, setCategory] = useState<DocumentCategory>('OTHER');
  const [error, setError] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  if (!open) return null;

  const pickFile = (candidate: File | null) => {
    setError('');
    if (!candidate) return;
    const lower = candidate.name.toLowerCase();
    if (!ACCEPTED_EXTS.some((ext) => lower.endsWith(ext))) {
      setError(`Unsupported file format. Allowed: ${ACCEPTED_EXTS.join(', ')}`);
      return;
    }
    setFile(candidate);
    if (!title) setTitle(candidate.name);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setSubmitting(true);
    setError('');
    try {
      await onUpload(file, title.trim(), category);
      setFile(null);
      setTitle('');
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="dnd-upload-title"
      className="fixed inset-0 bg-warm-text/40 flex items-center justify-center p-4 z-50"
    >
      <div className="w-full max-w-lg bg-warm-surface border border-warm-border rounded-xl p-6 shadow-lg space-y-4">
        <div className="flex justify-between items-center border-b border-warm-border pb-3">
          <h3 id="dnd-upload-title" className="text-sm font-bold text-warm-text flex items-center gap-2">
            <Upload className="w-4 h-4 text-olive" />
            <span>Upload Document</span>
          </h3>
          <button type="button" onClick={onClose} aria-label="Close modal" disabled={submitting}>
            <X className="w-4 h-4 text-warm-muted" />
          </button>
        </div>

        {error && (
          <div role="alert" className="p-2.5 text-xs bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md flex items-center gap-2">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4 text-xs">
          <div
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={(e) => {
              e.preventDefault();
              setIsDragging(false);
              pickFile(e.dataTransfer.files?.[0] || null);
            }}
            className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${
              isDragging ? 'border-olive bg-olive-light/40' : 'border-warm-border bg-warm-bg'
            }`}
          >
            <Upload className="w-6 h-6 text-olive mx-auto mb-2" />
            <p className="font-medium text-warm-text">
              {file ? file.name : 'Drag and drop a document here, or choose a file'}
            </p>
            <input
              type="file"
              aria-label="Choose document file"
              accept={ACCEPTED_EXTS.join(',')}
              onChange={(e) => pickFile(e.target.files?.[0] || null)}
              className="mt-3 text-xs"
            />
          </div>

          <input
            type="text"
            aria-label="Document title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Document title (optional)"
            className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md text-warm-text"
          />

          <select
            aria-label="Document category"
            value={category}
            onChange={(e) => setCategory(e.target.value as DocumentCategory)}
            className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md text-warm-text"
          >
            {['HR', 'LEGAL', 'FINANCE', 'ENGINEERING', 'RESEARCH', 'SALES', 'OPERATIONS', 'OTHER'].map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>

          <div className="flex justify-end gap-2">
            <button type="button" onClick={onClose} disabled={submitting} className="px-4 py-2 bg-warm-bg border border-warm-border rounded-md">
              Cancel
            </button>
            <button type="submit" disabled={!file || submitting} className="px-4 py-2 bg-olive text-white rounded-md disabled:opacity-50">
              {submitting ? 'Uploading...' : 'Upload'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
