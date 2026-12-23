import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileText,
  Upload,
  Plus,
  Trash2,
  Eye,
  Filter,
  CheckCircle2,
  Clock,
  AlertCircle,
  X,
  Download,
} from 'lucide-react';
import { apiDownloadBlob, apiRequest } from '../../services/api';
import { DocumentCategory, DocumentItem, ProcessingStatus } from '../../types';
import { useAuth } from '../../store/AuthContext';

export const DocumentsPage: React.FC = () => {
  const navigate = useNavigate();
  const { activeWorkspace } = useAuth();
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [isUploadOpen, setIsUploadOpen] = useState(false);
  const [fileToUpload, setFileToUpload] = useState<File | null>(null);
  const [uploadTitle, setUploadTitle] = useState('');
  const [uploadCategory, setUploadCategory] = useState<DocumentCategory>('OTHER');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgressStatus, setUploadProgressStatus] = useState<ProcessingStatus | null>(null);
  const timersRef = useRef<number[]>([]);

  const clearTimers = () => {
    timersRef.current.forEach((t) => window.clearTimeout(t));
    timersRef.current = [];
  };

  useEffect(() => clearTimers, []);

  const fetchDocuments = async () => {
    setIsLoading(true);
    setError('');
    try {
      const endpoint =
        selectedCategory !== 'ALL' ? `/documents?category=${selectedCategory}` : '/documents';
      const data = await apiRequest<DocumentItem[]>(endpoint);
      setDocuments(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed loading documents.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [selectedCategory, activeWorkspace?.id]);

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!fileToUpload) return;

    clearTimers();
    setIsUploading(true);
    setError('');
    setUploadProgressStatus('UPLOADED');

    const formData = new FormData();
    formData.append('file', fileToUpload);
    if (uploadTitle.trim()) formData.append('title', uploadTitle.trim());
    formData.append('category', uploadCategory);

    timersRef.current.push(
      window.setTimeout(() => setUploadProgressStatus('PARSING'), 400),
      window.setTimeout(() => setUploadProgressStatus('CHUNKING'), 800),
      window.setTimeout(() => setUploadProgressStatus('EMBEDDING'), 1200)
    );

    try {
      await apiRequest<DocumentItem>('/documents/upload', { method: 'POST', body: formData });
      clearTimers();
      setUploadProgressStatus('READY');
      setIsUploadOpen(false);
      setFileToUpload(null);
      setUploadTitle('');
      setIsUploading(false);
      setUploadProgressStatus(null);
      fetchDocuments();
    } catch (err) {
      clearTimers();
      setError(err instanceof Error ? err.message : 'Upload failed.');
      setIsUploading(false);
      setUploadProgressStatus('FAILED');
    }
  };

  const handleDelete = async (docId: string, title: string) => {
    if (!window.confirm(`Delete "${title}"?`)) return;
    setError('');
    try {
      await apiRequest(`/documents/${docId}`, { method: 'DELETE' });
      fetchDocuments();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed deleting document.');
    }
  };

  const renderStatus = (status: ProcessingStatus) => {
    if (status === 'READY') {
      return (
        <span className="inline-flex items-center gap-1.5 text-[11px] text-status-success font-medium">
          <CheckCircle2 className="w-3.5 h-3.5" /> {status}
        </span>
      );
    }
    if (status === 'FAILED') {
      return (
        <span className="inline-flex items-center gap-1.5 text-[11px] text-status-danger font-medium">
          <AlertCircle className="w-3.5 h-3.5" /> {status}
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1.5 text-[11px] text-status-warning font-medium">
        <Clock className="w-3.5 h-3.5" /> {status}
      </span>
    );
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-warm-border pb-4">
        <div>
          <h1 className="text-xl font-bold text-warm-text tracking-tight">Documents</h1>
          <p className="text-xs text-warm-muted mt-0.5">
            Manage, process, and index enterprise document files
          </p>
        </div>
        <button
          type="button"
          onClick={() => setIsUploadOpen(true)}
          className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover inline-flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          <span>Upload Document</span>
        </button>
      </div>

      {error && (
        <div
          role="alert"
          className="p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md text-xs flex items-center gap-2"
        >
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs border-b border-warm-border/60">
        <span className="text-warm-muted font-medium mr-2 flex items-center gap-1">
          <Filter className="w-3.5 h-3.5" /> Filter:
        </span>
        {['ALL', 'HR', 'LEGAL', 'FINANCE', 'ENGINEERING', 'RESEARCH', 'SALES', 'OPERATIONS', 'OTHER'].map(
          (cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setSelectedCategory(cat)}
              className={`px-3 py-1.5 rounded-md font-medium ${
                selectedCategory === cat
                  ? 'bg-olive text-white'
                  : 'bg-warm-surface border border-warm-border text-warm-text hover:bg-warm-bg'
              }`}
            >
              {cat}
            </button>
          )
        )}
      </div>

      <div className="bg-warm-surface border border-warm-border rounded-xl shadow-sm overflow-hidden">
        {isLoading ? (
          <div className="py-12 text-center text-xs text-warm-muted">
            Loading workspace documents...
          </div>
        ) : documents.length === 0 ? (
          <div className="py-12 text-center text-xs text-warm-muted space-y-2">
            <FileText className="w-8 h-8 text-warm-border mx-auto" />
            <p className="font-medium text-warm-text">No documents found in this category.</p>
          </div>
        ) : (
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-warm-bg border-b border-warm-border text-warm-muted font-medium">
                <th scope="col" className="py-3 px-4">Title / File</th>
                <th scope="col" className="py-3 px-4">Category</th>
                <th scope="col" className="py-3 px-4">Format</th>
                <th scope="col" className="py-3 px-4">Size</th>
                <th scope="col" className="py-3 px-4">Status</th>
                <th scope="col" className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-warm-border/60">
              {documents.map((doc) => (
                <tr key={doc.id} className="hover:bg-warm-bg/50">
                  <td className="py-3 px-4 font-medium text-warm-text">
                    <div className="flex items-center gap-2.5">
                      <FileText className="w-4 h-4 text-olive flex-shrink-0" />
                      <div>
                        <p className="font-semibold text-warm-text truncate max-w-[240px]">
                          {doc.title}
                        </p>
                        <p className="text-[10px] text-warm-muted truncate">{doc.filename}</p>
                      </div>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 text-[10px] font-semibold bg-warm-bg border border-warm-border rounded text-warm-text">
                      {doc.category}
                    </span>
                  </td>
                  <td className="py-3 px-4 font-mono text-[11px] text-warm-muted">
                    {doc.file_type}
                  </td>
                  <td className="py-3 px-4 text-warm-muted font-mono">
                    {Math.round(doc.file_size_bytes / 1024)} KB
                  </td>
                  <td className="py-3 px-4">{renderStatus(doc.status)}</td>
                  <td className="py-3 px-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => navigate(`/app/documents/${doc.id}`)}
                        aria-label={`View ${doc.title}`}
                        className="p-1.5 hover:bg-warm-bg border border-warm-border rounded text-warm-text"
                      >
                        <Eye className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          apiDownloadBlob(`/documents/${doc.id}/download`, doc.filename).catch(
                            (err) => setError(err instanceof Error ? err.message : 'Download failed.')
                          )
                        }
                        aria-label={`Download ${doc.title}`}
                        className="p-1.5 hover:bg-warm-bg border border-warm-border rounded text-warm-text"
                      >
                        <Download className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDelete(doc.id, doc.title)}
                        aria-label={`Delete ${doc.title}`}
                        className="p-1.5 hover:bg-status-danger/10 border border-warm-border rounded text-status-danger"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {isUploadOpen && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 bg-warm-text/40 flex items-center justify-center p-4 z-50"
        >
          <div className="w-full max-w-lg bg-warm-surface border border-warm-border rounded-xl p-6 shadow-lg space-y-4">
            <div className="flex justify-between items-center border-b border-warm-border pb-3">
              <h3 className="text-sm font-bold text-warm-text flex items-center gap-2">
                <Upload className="w-4 h-4 text-olive" />
                <span>Upload &amp; Index Document</span>
              </h3>
              <button
                type="button"
                aria-label="Close upload modal"
                onClick={() => !isUploading && setIsUploadOpen(false)}
                className="text-warm-muted hover:text-warm-text"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleUploadSubmit} className="space-y-4 text-xs">
              <div>
                <label htmlFor="upload-file" className="block font-medium text-warm-text mb-1">
                  Select File (PDF, DOCX, TXT, XLSX, CSV)
                </label>
                <input
                  id="upload-file"
                  type="file"
                  required
                  accept=".pdf,.docx,.txt,.xlsx,.csv"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) {
                      setFileToUpload(f);
                      if (!uploadTitle) setUploadTitle(f.name);
                    }
                  }}
                  className="w-full text-xs text-warm-text"
                />
              </div>
              <div>
                <label htmlFor="upload-title" className="block font-medium text-warm-text mb-1">
                  Document Title (Optional)
                </label>
                <input
                  id="upload-title"
                  type="text"
                  value={uploadTitle}
                  onChange={(e) => setUploadTitle(e.target.value)}
                  className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                />
              </div>
              <div>
                <label htmlFor="upload-cat" className="block font-medium text-warm-text mb-1">
                  Category
                </label>
                <select
                  id="upload-cat"
                  value={uploadCategory}
                  onChange={(e) => setUploadCategory(e.target.value as DocumentCategory)}
                  className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                >
                  {['HR', 'LEGAL', 'FINANCE', 'ENGINEERING', 'RESEARCH', 'SALES', 'OPERATIONS', 'OTHER'].map(
                    (cat) => (
                      <option key={cat} value={cat}>
                        {cat}
                      </option>
                    )
                  )}
                </select>
              </div>
              {isUploading && (
                <div className="bg-warm-bg border border-warm-border rounded-md p-3 text-xs">
                  Status: <span className="font-semibold text-olive">{uploadProgressStatus}</span>
                </div>
              )}
              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setIsUploadOpen(false)}
                  disabled={isUploading}
                  className="px-4 py-2 bg-warm-bg border border-warm-border rounded-md font-medium text-warm-text"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isUploading || !fileToUpload}
                  className="px-4 py-2 bg-olive text-white rounded-md font-medium hover:bg-olive-hover disabled:opacity-50"
                >
                  {isUploading ? 'Ingesting...' : 'Start Ingestion'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
