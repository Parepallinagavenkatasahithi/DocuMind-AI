import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileText,
  Upload,
  Plus,
  Trash2,
  Download,
  Eye,
  Filter,
  CheckCircle2,
  Clock,
  AlertCircle,
  X,
  Layers,
} from 'lucide-react';
import { apiRequest } from '../../services/api';
import { DocumentCategory, DocumentFileType, DocumentItem, ProcessingStatus } from '../../types';

export const DocumentsPage: React.FC = () => {
  const navigate = useNavigate();
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [isLoading, setIsLoading] = useState(true);

  // Upload Modal State
  const [isUploadOpen, setIsUploadOpen] = useState(false);
  const [fileToUpload, setFileToUpload] = useState<File | null>(null);
  const [uploadTitle, setUploadTitle] = useState('');
  const [uploadCategory, setUploadCategory] = useState<DocumentCategory>('OTHER');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgressStatus, setUploadProgressStatus] = useState<ProcessingStatus | null>(null);

  const fetchDocuments = async () => {
    setIsLoading(true);
    try {
      const endpoint = selectedCategory !== 'ALL' ? `/documents?category=${selectedCategory}` : '/documents';
      const data = await apiRequest<DocumentItem[]>(endpoint);
      setDocuments(data);
    } catch (err) {
      console.error('Failed fetching documents:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [selectedCategory]);

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!fileToUpload) return;

    setIsUploading(true);
    setUploadProgressStatus('UPLOADED');

    const formData = new FormData();
    formData.append('file', fileToUpload);
    if (uploadTitle) formData.append('title', uploadTitle);
    formData.append('category', uploadCategory);

    try {
      // Timeline simulation for UI status demonstration
      setTimeout(() => setUploadProgressStatus('PARSING'), 400);
      setTimeout(() => setUploadProgressStatus('CHUNKING'), 800);
      setTimeout(() => setUploadProgressStatus('EMBEDDING'), 1200);

      await apiRequest<DocumentItem>('/documents/upload', {
        method: 'POST',
        body: formData,
      });

      setUploadProgressStatus('READY');
      setTimeout(() => {
        setIsUploadOpen(false);
        setFileToUpload(null);
        setUploadTitle('');
        setIsUploading(false);
        setUploadProgressStatus(null);
        fetchDocuments();
      }, 600);
    } catch (err: any) {
      alert(err.message || 'Upload failed');
      setIsUploading(false);
      setUploadProgressStatus('FAILED');
    }
  };

  const handleDelete = async (docId: string, title: string) => {
    if (!window.confirm(`Are you sure you want to delete "${title}"?`)) return;
    try {
      await apiRequest(`/documents/${docId}`, { method: 'DELETE' });
      fetchDocuments();
    } catch (err: any) {
      alert(err.message || 'Failed deleting document');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-warm-border pb-4">
        <div>
          <h1 className="text-xl font-bold text-warm-text tracking-tight">Documents</h1>
          <p className="text-xs text-warm-muted mt-0.5">Manage, process, and index enterprise document files</p>
        </div>
        <button
          onClick={() => setIsUploadOpen(true)}
          className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover transition-colors inline-flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          <span>Upload Document</span>
        </button>
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs border-b border-warm-border/60">
        <span className="text-warm-muted font-medium mr-2 flex items-center gap-1">
          <Filter className="w-3.5 h-3.5" /> Filter:
        </span>
        {['ALL', 'HR', 'LEGAL', 'FINANCE', 'ENGINEERING', 'RESEARCH', 'SALES', 'OPERATIONS', 'OTHER'].map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={`px-3 py-1.5 rounded-md font-medium transition-colors ${
              selectedCategory === cat
                ? 'bg-olive text-white'
                : 'bg-warm-surface border border-warm-border text-warm-text hover:bg-warm-bg'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Main Documents Table */}
      <div className="bg-warm-surface border border-warm-border rounded-xl shadow-sm overflow-hidden">
        {isLoading ? (
          <div className="py-12 text-center text-xs text-warm-muted">Loading workspace documents...</div>
        ) : documents.length === 0 ? (
          <div className="py-12 text-center text-xs text-warm-muted space-y-2">
            <FileText className="w-8 h-8 text-warm-border mx-auto" />
            <p className="font-medium text-warm-text">No documents found in this category.</p>
            <p>Upload a document to index it in your workspace.</p>
          </div>
        ) : (
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-warm-bg border-b border-warm-border text-warm-muted font-medium">
                <th className="py-3 px-4">Title / File</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Format</th>
                <th className="py-3 px-4">Size</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-warm-border/60">
              {documents.map((doc) => (
                <tr key={doc.id} className="hover:bg-warm-bg/50 transition-colors">
                  <td className="py-3 px-4 font-medium text-warm-text">
                    <div className="flex items-center gap-2.5">
                      <FileText className="w-4 h-4 text-olive flex-shrink-0" />
                      <div>
                        <p className="font-semibold text-warm-text truncate max-w-[240px]">{doc.title}</p>
                        <p className="text-[10px] text-warm-muted truncate">{doc.filename}</p>
                      </div>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 text-[10px] font-semibold bg-warm-bg border border-warm-border rounded text-warm-text">
                      {doc.category}
                    </span>
                  </td>
                  <td className="py-3 px-4 font-mono text-[11px] text-warm-muted">{doc.file_type}</td>
                  <td className="py-3 px-4 text-warm-muted font-mono">{Math.round(doc.file_size_bytes / 1024)} KB</td>
                  <td className="py-3 px-4">
                    <span className="inline-flex items-center gap-1.5 text-[11px] text-status-success font-medium">
                      <CheckCircle2 className="w-3.5 h-3.5 text-status-success" />
                      {doc.status}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        onClick={() => navigate(`/app/documents/${doc.id}`)}
                        className="p-1.5 hover:bg-warm-bg border border-warm-border rounded text-warm-text transition-colors"
                        title="Open Document Viewer"
                      >
                        <Eye className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={() => handleDelete(doc.id, doc.title)}
                        className="p-1.5 hover:bg-status-danger/10 border border-warm-border rounded text-status-danger transition-colors"
                        title="Delete Document"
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

      {/* Document Upload Modal with Processing Timeline */}
      {isUploadOpen && (
        <div className="fixed inset-0 bg-warm-text/40 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="w-full max-w-lg bg-warm-surface border border-warm-border rounded-xl p-6 shadow-lg space-y-4">
            <div className="flex justify-between items-center border-b border-warm-border pb-3">
              <h3 className="text-sm font-bold text-warm-text flex items-center gap-2">
                <Upload className="w-4 h-4 text-olive" />
                <span>Upload & Index Document</span>
              </h3>
              <button
                onClick={() => !isUploading && setIsUploadOpen(false)}
                className="text-warm-muted hover:text-warm-text"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleUploadSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-warm-text mb-1">Select File (PDF, DOCX, TXT, XLSX, CSV)</label>
                <input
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
                  className="w-full text-xs text-warm-text file:mr-4 file:py-2 file:px-3 file:rounded-md file:border-0 file:text-xs file:font-semibold file:bg-olive-light file:text-olive hover:file:bg-olive hover:file:text-white"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-warm-text mb-1">Document Title (Optional)</label>
                <input
                  type="text"
                  value={uploadTitle}
                  onChange={(e) => setUploadTitle(e.target.value)}
                  placeholder="Enter descriptive title"
                  className="w-full px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-warm-text mb-1">Category</label>
                <select
                  value={uploadCategory}
                  onChange={(e) => setUploadCategory(e.target.value as DocumentCategory)}
                  className="w-full px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
                >
                  {['HR', 'LEGAL', 'FINANCE', 'ENGINEERING', 'RESEARCH', 'SALES', 'OPERATIONS', 'OTHER'].map((cat) => (
                    <option key={cat} value={cat}>
                      {cat}
                    </option>
                  ))}
                </select>
              </div>

              {/* Processing Timeline Indicator */}
              {isUploading && (
                <div className="bg-warm-bg border border-warm-border rounded-md p-3 space-y-2 text-xs">
                  <p className="font-semibold text-warm-text border-b border-warm-border pb-1">Processing Pipeline Timeline</p>
                  <div className="space-y-1.5">
                    <div className="flex items-center gap-2 text-status-success font-medium">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>File validated & saved</span>
                    </div>
                    <div className={`flex items-center gap-2 ${['PARSING', 'CHUNKING', 'EMBEDDING', 'READY'].includes(uploadProgressStatus || '') ? 'text-status-success' : 'text-warm-muted'}`}>
                      <Clock className="w-3.5 h-3.5" />
                      <span>Extracting content & structure</span>
                    </div>
                    <div className={`flex items-center gap-2 ${['CHUNKING', 'EMBEDDING', 'READY'].includes(uploadProgressStatus || '') ? 'text-status-success' : 'text-warm-muted'}`}>
                      <Clock className="w-3.5 h-3.5" />
                      <span>Creating searchable chunks</span>
                    </div>
                    <div className={`flex items-center gap-2 ${uploadProgressStatus === 'READY' ? 'text-status-success' : 'text-warm-muted'}`}>
                      <Clock className="w-3.5 h-3.5" />
                      <span>Generating embeddings & vector index</span>
                    </div>
                  </div>
                </div>
              )}

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setIsUploadOpen(false)}
                  disabled={isUploading}
                  className="px-4 py-2 bg-warm-bg border border-warm-border rounded-md text-xs font-medium text-warm-text hover:bg-warm-subtle"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isUploading || !fileToUpload}
                  className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover transition-colors disabled:opacity-50"
                >
                  {isUploading ? 'Ingesting Document...' : 'Start Ingestion'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
