import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  FileText,
  FolderKanban,
  ArrowRight,
  Upload,
  FileCheck,
  Zap,
  GitCompare,
  AlertCircle,
} from 'lucide-react';
import { useAuth } from '../../store/AuthContext';
import { apiRequest } from '../../services/api';
import { Collection, Conversation, DocumentItem } from '../../types';

export const DashboardPage: React.FC = () => {
  const { user, activeWorkspace } = useAuth();
  const navigate = useNavigate();

  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [collections, setCollections] = useState<Collection[]>([]);
  const [recentConv, setRecentConv] = useState<Conversation | null>(null);
  const [askQuery, setAskQuery] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      if (!activeWorkspace) return;
      setIsLoading(true);
      setError('');
      try {
        const [docs, cols, convs] = await Promise.all([
          apiRequest<DocumentItem[]>('/documents'),
          apiRequest<Collection[]>('/collections'),
          apiRequest<Conversation[]>('/assistant/conversations').catch(() => []),
        ]);
        setDocuments(docs);
        setCollections(cols);
        setRecentConv(convs[0] || null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed loading workspace overview.');
      } finally {
        setIsLoading(false);
      }
    };
    fetchData();
  }, [activeWorkspace]);

  const handleAskSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (askQuery.trim()) {
      navigate(`/app/assistant?query=${encodeURIComponent(askQuery.trim())}`);
    }
  };

  const getStatusClass = (status: string) => {
    if (status === 'READY') return 'text-status-success';
    if (status === 'FAILED') return 'text-status-danger';
    return 'text-status-warning';
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold text-warm-text tracking-tight">
          Welcome, {user?.full_name?.split(' ')[0] || 'User'}
        </h1>
        <p className="text-xs text-warm-muted mt-1">
          What would you like to find in your documents today?
        </p>
      </div>

      {error && (
        <div
          role="alert"
          className="p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-lg text-xs flex items-center gap-2"
        >
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-olive uppercase tracking-wider">
              <Sparkles className="w-4 h-4 text-terracotta" />
              <span>Document Intelligence Query</span>
            </div>
            <form onSubmit={handleAskSubmit} className="flex gap-2">
              <input
                type="text"
                aria-label="Ask DocuMind"
                value={askQuery}
                onChange={(e) => setAskQuery(e.target.value)}
                placeholder="Ask DocuMind anything about your documents..."
                className="flex-1 px-4 py-2.5 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text placeholder:text-warm-muted"
              />
              <button
                type="submit"
                className="px-5 py-2.5 bg-olive text-white rounded-md font-medium text-sm hover:bg-olive-hover transition-colors flex items-center gap-2 flex-shrink-0"
              >
                <span>Ask</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>

            <div className="pt-2 border-t border-warm-border/60 flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => navigate('/app/documents')}
                className="px-3 py-1.5 text-xs bg-warm-bg hover:bg-warm-subtle text-warm-text border border-warm-border rounded-md flex items-center gap-1.5 font-medium"
              >
                <FileCheck className="w-3.5 h-3.5 text-olive" />
                <span>Summarize a document</span>
              </button>
              <button
                type="button"
                onClick={() => navigate('/app/compare')}
                className="px-3 py-1.5 text-xs bg-warm-bg hover:bg-warm-subtle text-warm-text border border-warm-border rounded-md flex items-center gap-1.5 font-medium"
              >
                <GitCompare className="w-3.5 h-3.5 text-terracotta" />
                <span>Compare documents</span>
              </button>
              <button
                type="button"
                onClick={() => navigate('/app/search')}
                className="px-3 py-1.5 text-xs bg-warm-bg hover:bg-warm-subtle text-warm-text border border-warm-border rounded-md flex items-center gap-1.5 font-medium"
              >
                <Zap className="w-3.5 h-3.5 text-status-warning" />
                <span>Hybrid Search</span>
              </button>
            </div>
          </div>

          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex justify-between items-center border-b border-warm-border pb-3">
              <h2 className="text-sm font-bold text-warm-text flex items-center gap-2">
                <FileText className="w-4 h-4 text-warm-muted" />
                <span>Recent Documents</span>
              </h2>
              <button
                type="button"
                onClick={() => navigate('/app/documents')}
                className="text-xs text-olive font-medium hover:underline flex items-center gap-1"
              >
                <span>View all ({documents.length})</span>
                <ArrowRight className="w-3 h-3" />
              </button>
            </div>

            {isLoading ? (
              <div className="py-8 text-center text-xs text-warm-muted">Loading documents...</div>
            ) : documents.length === 0 ? (
              <div className="py-8 text-center space-y-3 bg-warm-bg border border-dashed border-warm-border rounded-lg p-6">
                <Upload className="w-6 h-6 text-olive mx-auto" />
                <p className="text-xs text-warm-muted">
                  Upload your first document to start asking grounded questions.
                </p>
                <button
                  type="button"
                  onClick={() => navigate('/app/documents')}
                  className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover"
                >
                  Upload document
                </button>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-warm-border text-warm-muted font-medium">
                      <th scope="col" className="pb-2">Document</th>
                      <th scope="col" className="pb-2">Type</th>
                      <th scope="col" className="pb-2">Status</th>
                      <th scope="col" className="pb-2 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-warm-border/60">
                    {documents.slice(0, 5).map((doc) => (
                      <tr key={doc.id} className="hover:bg-warm-bg/60">
                        <td className="py-2.5 pr-3 font-medium text-warm-text truncate max-w-[200px]">
                          {doc.title}
                        </td>
                        <td className="py-2.5 pr-3 font-mono text-[11px]">{doc.file_type}</td>
                        <td className={`py-2.5 pr-3 font-medium text-[11px] ${getStatusClass(doc.status)}`}>
                          {doc.status}
                        </td>
                        <td className="py-2.5 text-right">
                          <button
                            type="button"
                            onClick={() => navigate(`/app/documents/${doc.id}`)}
                            className="px-2.5 py-1 text-[11px] bg-warm-bg border border-warm-border rounded hover:border-olive text-warm-text font-medium"
                          >
                            Open
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex items-center gap-2 border-b border-warm-border pb-3">
              <Sparkles className="w-4 h-4 text-terracotta" />
              <h3 className="text-sm font-bold text-warm-text">Recent Assistant Session</h3>
            </div>
            {recentConv ? (
              <div className="bg-warm-bg border border-warm-border rounded-md p-3 space-y-2 text-xs">
                <p className="font-semibold text-warm-text truncate">{recentConv.title}</p>
                <p className="text-[11px] text-warm-muted">
                  Updated {new Date(recentConv.updated_at).toLocaleDateString()}
                </p>
                <button
                  type="button"
                  onClick={() => navigate('/app/assistant')}
                  className="text-[11px] text-olive font-semibold hover:underline"
                >
                  Open conversation →
                </button>
              </div>
            ) : (
              <p className="text-xs text-warm-muted">
                No conversations yet. Ask a question to create your first grounded session.
              </p>
            )}
          </div>

          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-3">
            <div className="flex justify-between items-center border-b border-warm-border pb-2">
              <h3 className="text-sm font-bold text-warm-text flex items-center gap-2">
                <FolderKanban className="w-4 h-4 text-olive" />
                <span>Collections</span>
              </h3>
              <button
                type="button"
                onClick={() => navigate('/app/collections')}
                className="text-xs text-olive font-medium hover:underline"
              >
                Manage
              </button>
            </div>
            {collections.length === 0 ? (
              <p className="text-xs text-warm-muted">No collections created yet.</p>
            ) : (
              collections.slice(0, 3).map((col) => (
                <div
                  key={col.id}
                  className="bg-warm-bg border border-warm-border rounded-md p-2.5 text-xs flex justify-between"
                >
                  <span className="font-semibold text-warm-text truncate">{col.name}</span>
                  <span className="text-warm-muted">{col.document_count}</span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
