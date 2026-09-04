import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  FileText,
  ChevronLeft,
  ChevronRight,
  Download,
  Sparkles,
  Layers,
  Clock,
  Tag,
  CheckCircle2,
  FileCheck,
  Zap,
} from 'lucide-react';
import { apiRequest } from '../../services/api';
import { DocumentCategory, DocumentItem, SummarizeResponse } from '../../types';

export const DocumentViewerPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [document, setDocument] = useState<DocumentItem | null>(null);
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [summaryData, setSummaryData] = useState<SummarizeResponse | null>(null);
  const [isSummarizing, setIsSummarizing] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchDetail = async () => {
      if (!id) return;
      setIsLoading(true);
      try {
        const data = await apiRequest<DocumentItem>(`/documents/${id}`);
        setDocument(data);
      } catch (err) {
        console.error('Failed loading document detail:', err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchDetail();
  }, [id]);

  const handleSummarize = async () => {
    if (!id) return;
    setIsSummarizing(true);
    try {
      const res = await apiRequest<SummarizeResponse>('/intelligence/summarize', {
        method: 'POST',
        body: JSON.stringify({ document_id: id }),
      });
      setSummaryData(res);
    } catch (err: any) {
      alert(err.message || 'Failed summarizing document.');
    } finally {
      setIsSummarizing(false);
    }
  };

  if (isLoading) {
    return <div className="p-8 text-center text-xs text-warm-muted">Loading document viewer...</div>;
  }

  if (!document) {
    return <div className="p-8 text-center text-xs text-status-danger">Document not found.</div>;
  }

  const chunksOnCurrentPage = document.chunks_preview?.filter(
    (c) => (c.page_number || 1) === currentPage
  ) || document.chunks_preview || [];

  return (
    <div className="space-y-4 max-w-7xl mx-auto h-[calc(100vh-100px)] flex flex-col">
      {/* Top Controls Bar */}
      <div className="bg-warm-surface border border-warm-border rounded-xl p-3 px-4 flex items-center justify-between shadow-sm flex-shrink-0">
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/app/documents')}
            className="p-1.5 hover:bg-warm-bg border border-warm-border rounded text-warm-text transition-colors"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <div>
            <h2 className="text-sm font-bold text-warm-text truncate max-w-xs sm:max-w-md">{document.title}</h2>
            <div className="flex items-center gap-2 text-[11px] text-warm-muted">
              <span className="font-mono">{document.filename}</span>
              <span>•</span>
              <span className="font-semibold text-olive">{document.category}</span>
            </div>
          </div>
        </div>

        {/* Page Navigation & Actions */}
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1.5 bg-warm-bg border border-warm-border rounded px-2 py-1 text-xs">
            <button
              onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
              disabled={currentPage <= 1}
              className="p-0.5 hover:text-olive disabled:opacity-30"
            >
              <ChevronLeft className="w-3.5 h-3.5" />
            </button>
            <span className="font-medium text-warm-text">
              Page {currentPage} of {document.page_count || 1}
            </span>
            <button
              onClick={() => setCurrentPage((p) => Math.min(document.page_count || 1, p + 1))}
              disabled={currentPage >= (document.page_count || 1)}
              className="p-0.5 hover:text-olive disabled:opacity-30"
            >
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <button
            onClick={handleSummarize}
            disabled={isSummarizing}
            className="px-3 py-1.5 bg-olive text-white rounded text-xs font-medium hover:bg-olive-hover transition-colors flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>{isSummarizing ? 'Summarizing...' : 'Summarize'}</span>
          </button>

          <a
            href={`/api/documents/${document.id}/download`}
            target="_blank"
            rel="noreferrer"
            className="p-1.5 hover:bg-warm-bg border border-warm-border rounded text-warm-text transition-colors"
            title="Download Original File"
          >
            <Download className="w-4 h-4" />
          </a>
        </div>
      </div>

      {/* Main Split-Pane Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 flex-1 min-h-0">
        {/* Left 2-Cols: Extracted Text & Highlighted Evidence */}
        <div className="lg:col-span-2 bg-warm-surface border border-warm-border rounded-xl p-6 shadow-sm overflow-y-auto space-y-6">
          {/* Summary Box if triggered */}
          {summaryData && (
            <div className="bg-olive-light/50 border border-olive/20 rounded-lg p-4 space-y-2 text-xs">
              <div className="flex items-center gap-1.5 text-olive font-semibold">
                <FileCheck className="w-4 h-4" />
                <span>Executive Summary</span>
              </div>
              <p className="text-warm-text leading-relaxed">{summaryData.executive_summary}</p>
            </div>
          )}

          {/* Extracted Page Text Chunks */}
          <div className="space-y-4">
            <h3 className="text-xs font-bold text-warm-muted uppercase tracking-wider border-b border-warm-border pb-2 flex items-center justify-between">
              <span>Parsed Text & Structural Chunks — Page {currentPage}</span>
              <span className="font-mono text-[10px] text-warm-muted">{chunksOnCurrentPage.length} chunks</span>
            </h3>

            {chunksOnCurrentPage.length === 0 ? (
              <div className="py-8 text-center text-xs text-warm-muted">No text chunks recorded for page {currentPage}.</div>
            ) : (
              chunksOnCurrentPage.map((chunk) => (
                <div key={chunk.id} className="bg-warm-bg border border-warm-border rounded-lg p-4 space-y-2 text-xs">
                  <div className="flex justify-between items-center text-warm-muted border-b border-warm-border/60 pb-1.5">
                    <span className="font-semibold text-warm-text text-[11px]">{chunk.section_title || 'Section Header'}</span>
                    <span className="font-mono text-[10px]">Chunk #{chunk.chunk_index}</span>
                  </div>
                  <p className="text-warm-text leading-relaxed font-mono whitespace-pre-wrap">{chunk.content}</p>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right 1-Col: Document Metadata & Version Selector */}
        <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-5 overflow-y-auto text-xs">
          <div>
            <h3 className="font-bold text-warm-text text-sm mb-3 border-b border-warm-border pb-2">Document Intelligence</h3>
            <div className="space-y-2 text-warm-muted">
              <div className="flex justify-between py-1 border-b border-warm-border/40">
                <span>File Format</span>
                <span className="font-mono text-warm-text font-semibold">{document.file_type}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-warm-border/40">
                <span>Category</span>
                <span className="text-olive font-semibold">{document.category}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-warm-border/40">
                <span>Total Pages</span>
                <span className="text-warm-text font-semibold">{document.page_count}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-warm-border/40">
                <span>Total Chunks</span>
                <span className="text-warm-text font-semibold">{document.chunk_count}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-warm-border/40">
                <span>Classification Score</span>
                <span className="text-status-success font-semibold">{Math.round(document.classification_confidence * 100)}%</span>
              </div>
            </div>
          </div>

          {/* Version History Selector */}
          <div>
            <h4 className="font-bold text-warm-text mb-2 flex items-center gap-1.5">
              <Clock className="w-3.5 h-3.5 text-warm-muted" />
              <span>Version History</span>
            </h4>
            <div className="space-y-1.5">
              {document.versions?.map((ver) => (
                <div
                  key={ver.id}
                  className={`p-2 rounded border text-xs flex justify-between items-center ${
                    ver.version_number === document.current_version_number
                      ? 'bg-olive-light border-olive/30 text-olive font-semibold'
                      : 'bg-warm-bg border-warm-border text-warm-muted'
                  }`}
                >
                  <span>v{ver.version_number} — {ver.change_summary || 'Uploaded'}</span>
                  <span className="text-[10px] font-mono">{new Date(ver.created_at).toLocaleDateString()}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
