import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  FileText,
  FolderKanban,
  ArrowRight,
  Upload,
  Layers,
  FileCheck,
  Zap,
  GitCompare,
  Search,
  ExternalLink,
} from 'lucide-react';
import { useAuth } from '../../store/AuthContext';
import { apiRequest } from '../../services/api';
import { Collection, DocumentItem } from '../../types';

export const DashboardPage: React.FC = () => {
  const { user, activeWorkspace } = useAuth();
  const navigate = useNavigate();

  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [collections, setCollections] = useState<Collection[]>([]);
  const [askQuery, setAskQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      if (!activeWorkspace) return;
      setIsLoading(true);
      try {
        const [docs, cols] = await Promise.all([
          apiRequest<DocumentItem[]>('/documents'),
          apiRequest<Collection[]>('/collections'),
        ]);
        setDocuments(docs);
        setCollections(cols);
      } catch (err) {
        console.error('Error loading dashboard data:', err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchData();
  }, [activeWorkspace]);

  const handleAskSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (askQuery.trim()) {
      navigate(`/app/assistant?query=${encodeURIComponent(askQuery)}`);
    }
  };

  const getBadgeColor = (fileType: string) => {
    switch (fileType) {
      case 'PDF':
        return 'bg-terracotta/10 text-terracotta border-terracotta/20';
      case 'DOCX':
        return 'bg-olive/10 text-olive border-olive/20';
      case 'XLSX':
      case 'CSV':
        return 'bg-status-success/10 text-status-success border-status-success/20';
      default:
        return 'bg-warm-subtle text-warm-muted border-warm-border';
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Top Greeting Header */}
      <div>
        <h1 className="text-2xl font-bold text-warm-text tracking-tight">
          Good morning, {user?.full_name?.split(' ')[0] || 'User'}
        </h1>
        <p className="text-xs text-warm-muted mt-1">
          What would you like to find in your documents today?
        </p>
      </div>

      {/* Main AI Query Area & Right Assistant Panel Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Center Area */}
        <div className="lg:col-span-2 space-y-6">
          {/* Ask DocuMind Search Box */}
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-olive uppercase tracking-wider">
              <Sparkles className="w-4 h-4 text-terracotta" />
              <span>Document Intelligence Query</span>
            </div>
            <form onSubmit={handleAskSubmit} className="flex gap-2">
              <input
                type="text"
                value={askQuery}
                onChange={(e) => setAskQuery(e.target.value)}
                placeholder="Ask DocuMind anything about your documents..."
                className="flex-1 px-4 py-2.5 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text placeholder:text-warm-muted"
              />
              <button
                type="submit"
                className="px-5 py-2.5 bg-olive text-white rounded-md font-medium text-sm hover:bg-olive-hover transition-colors flex items-center gap-2 flex-shrink-0"
              >
                <span>Ask DocuMind</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>

            {/* Quick Actions */}
            <div className="pt-2 border-t border-warm-border/60 flex flex-wrap gap-2">
              <button
                onClick={() => navigate('/app/assistant')}
                className="px-3 py-1.5 text-xs bg-warm-bg hover:bg-warm-subtle text-warm-text border border-warm-border rounded-md flex items-center gap-1.5 transition-colors font-medium"
              >
                <FileCheck className="w-3.5 h-3.5 text-olive" />
                <span>Summarize a document</span>
              </button>

              <button
                onClick={() => navigate('/app/compare')}
                className="px-3 py-1.5 text-xs bg-warm-bg hover:bg-warm-subtle text-warm-text border border-warm-border rounded-md flex items-center gap-1.5 transition-colors font-medium"
              >
                <GitCompare className="w-3.5 h-3.5 text-terracotta" />
                <span>Compare documents</span>
              </button>

              <button
                onClick={() => navigate('/app/search')}
                className="px-3 py-1.5 text-xs bg-warm-bg hover:bg-warm-subtle text-warm-text border border-warm-border rounded-md flex items-center gap-1.5 transition-colors font-medium"
              >
                <Zap className="w-3.5 h-3.5 text-status-warning" />
                <span>Extract key information</span>
              </button>
            </div>
          </div>

          {/* Recent Documents Section */}
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex justify-between items-center border-b border-warm-border pb-3">
              <h2 className="text-sm font-bold text-warm-text flex items-center gap-2">
                <FileText className="w-4 h-4 text-warm-muted" />
                <span>Recent Documents</span>
              </h2>
              <button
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
              /* Empty State */
              <div className="py-8 text-center space-y-3 bg-warm-bg border border-dashed border-warm-border rounded-lg p-6">
                <div className="w-10 h-10 rounded-full bg-olive-light text-olive mx-auto flex items-center justify-center">
                  <Upload className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-warm-text">Your workspace is ready.</h3>
                  <p className="text-xs text-warm-muted mt-0.5">Upload your first document to start asking questions.</p>
                </div>
                <button
                  onClick={() => navigate('/app/documents')}
                  className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover transition-colors inline-flex items-center gap-2"
                >
                  <Upload className="w-3.5 h-3.5" />
                  <span>Upload document</span>
                </button>
              </div>
            ) : (
              /* Compact Data Table */
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-warm-border text-warm-muted font-medium">
                      <th className="pb-2">Document</th>
                      <th className="pb-2">Type</th>
                      <th className="pb-2">Status</th>
                      <th className="pb-2">Pages</th>
                      <th className="pb-2 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-warm-border/60">
                    {documents.slice(0, 5).map((doc) => (
                      <tr key={doc.id} className="hover:bg-warm-bg/60 transition-colors">
                        <td className="py-2.5 pr-3 font-medium text-warm-text">
                          <div className="flex items-center gap-2">
                            <FileText className="w-4 h-4 text-warm-muted flex-shrink-0" />
                            <span className="truncate max-w-[200px]">{doc.title}</span>
                          </div>
                        </td>
                        <td className="py-2.5 pr-3">
                          <span className={`px-2 py-0.5 text-[10px] font-semibold rounded border ${getBadgeColor(doc.file_type)}`}>
                            {doc.file_type}
                          </span>
                        </td>
                        <td className="py-2.5 pr-3">
                          <span className="inline-flex items-center gap-1 text-[11px] text-status-success font-medium">
                            <span className="w-1.5 h-1.5 rounded-full bg-status-success"></span>
                            {doc.status}
                          </span>
                        </td>
                        <td className="py-2.5 pr-3 text-warm-muted">{doc.page_count || 1}</td>
                        <td className="py-2.5 text-right">
                          <button
                            onClick={() => navigate(`/app/documents/${doc.id}`)}
                            className="px-2.5 py-1 text-[11px] bg-warm-bg border border-warm-border rounded hover:border-olive text-warm-text font-medium transition-colors"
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

          {/* Collections Section */}
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex justify-between items-center border-b border-warm-border pb-3">
              <h2 className="text-sm font-bold text-warm-text flex items-center gap-2">
                <FolderKanban className="w-4 h-4 text-warm-muted" />
                <span>Collections</span>
              </h2>
              <button
                onClick={() => navigate('/app/collections')}
                className="text-xs text-olive font-medium hover:underline flex items-center gap-1"
              >
                <span>View collections</span>
                <ArrowRight className="w-3 h-3" />
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {collections.slice(0, 3).map((col) => (
                <div
                  key={col.id}
                  onClick={() => navigate(`/app/collections`)}
                  className="bg-warm-bg border border-warm-border rounded-lg p-3 hover:border-olive transition-colors cursor-pointer space-y-1"
                >
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-semibold text-warm-text truncate">{col.name}</span>
                    <FolderKanban className="w-4 h-4 text-olive" />
                  </div>
                  <p className="text-[11px] text-warm-muted">{col.document_count} documents</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right-Side AI Assistant Panel */}
        <div className="space-y-6">
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex items-center gap-2 border-b border-warm-border pb-3">
              <Sparkles className="w-4 h-4 text-terracotta" />
              <div>
                <h3 className="text-sm font-bold text-warm-text">AI Assistant</h3>
                <p className="text-[11px] text-warm-muted">Get answers grounded in your documents</p>
              </div>
            </div>

            <div className="space-y-3 text-xs">
              <div className="bg-warm-bg border border-warm-border rounded-md p-3 space-y-2">
                <span className="text-[10px] font-semibold text-terracotta uppercase tracking-wider">Recent Grounded Answer</span>
                <p className="text-warm-text leading-relaxed font-normal">
                  "Employees are entitled to 24 days of annual leave per fiscal year. Unused leave can carry over up to 5 days [1]."
                </p>
                <div className="pt-2 border-t border-warm-border/60 flex items-center gap-2 text-[11px] text-warm-muted">
                  <FileText className="w-3.5 h-3.5 text-olive" />
                  <span className="truncate font-medium text-warm-text">Employee Handbook.pdf — Page 42</span>
                </div>
              </div>

              <div className="bg-warm-bg border border-warm-border rounded-md p-3 space-y-1.5">
                <span className="text-[10px] bg-olive-light text-olive font-semibold px-2 py-0.5 rounded">GROUNDING GUARANTEE</span>
                <p className="text-warm-muted text-[11px] leading-normal">
                  DocuMind strictly validates every citation against indexed chunk coordinates to prevent hallucination.
                </p>
              </div>
            </div>

            <div className="pt-2 border-t border-warm-border text-center">
              <p className="text-[11px] text-warm-muted">
                Tip: Organize your documents into collections for better accuracy and faster search.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
