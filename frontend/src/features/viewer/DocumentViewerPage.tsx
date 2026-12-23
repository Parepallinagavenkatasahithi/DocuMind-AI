import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, useSearchParams } from 'react-router-dom';
import {
  ChevronLeft,
  ChevronRight,
  Download,
  Sparkles,
  Clock,
  FileCheck,
  AlertCircle,
} from 'lucide-react';
import { apiDownloadBlob, apiRequest } from '../../services/api';
import { DocumentChunk, DocumentItem, SummarizeResponse } from '../../types';

export const DocumentViewerPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const initialPage = Math.max(1, Number(searchParams.get('page')) || 1);
  const [document, setDocument] = useState<DocumentItem | null>(null);
  const [chunks, setChunks] = useState<DocumentChunk[]>([]);
  const [currentPage, setCurrentPage] = useState<number>(initialPage);
  const [detailLevel, setDetailLevel] = useState<'EXECUTIVE' | 'DETAILED' | 'BULLETS'>('EXECUTIVE');
  const [summaryData, setSummaryData] = useState<SummarizeResponse | null>(null);
  const [isSummarizing, setIsSummarizing] = useState(false);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    setCurrentPage(initialPage);
  }, [initialPage]);

  useEffect(() => {
    const fetchDetail = async () => {
      if (!id) return;
      setIsLoading(true);
      setError('');
      try {
        const data = await apiRequest<DocumentItem>(`/documents/${id}`);
        setDocument(data);
        setChunks(data.chunks_preview || []);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed loading document.');
      } finally {
        setIsLoading(false);
      }
    };
    fetchDetail();
  }, [id]);

  useEffect(() => {
    if (!id) return;
    apiRequest<DocumentChunk[]>(`/documents/${id}/chunks?page=${currentPage}&limit=50`)
      .then((res) => setChunks(res))
      .catch(() => {
        // Keep preview fallback if /chunks is unavailable on older backend
      });
  }, [id, currentPage]);

  const handleSummarize = async () => {
    if (!id) return;
    setIsSummarizing(true);
    setError('');
    try {
      const res = await apiRequest<SummarizeResponse>('/intelligence/summarize', {
        method: 'POST',
        body: JSON.stringify({ document_id: id, detail_level: detailLevel }),
      });
      setSummaryData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed summarizing document.');
    } finally {
      setIsSummarizing(false);
    }
  };

  const handleDownload = async () => {
    if (!document) return;
    try {
      await apiDownloadBlob(`/documents/${document.id}/download`, document.filename);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed downloading file.');
    }
  };

  if (isLoading) {
    return <div className="p-8 text-center text-xs text-warm-muted">Loading document viewer...</div>;
  }

  if (!document) {
    return (
      <div className="p-8 text-center text-xs text-status-danger">
        {error || 'Document not found.'}
      </div>
    );
  }

  const pageChunks = chunks.filter((c) => (c.page_number || 1) === currentPage);
  const visibleChunks = pageChunks.length > 0 ? pageChunks : chunks;

  return (
    <div className="space-y-4 max-w-7xl mx-auto h-[calc(100vh-100px)] flex flex-col">
      {error && (
        <div
          role="alert"
          className="p-2.5 bg-status-danger/10 border border-status-danger/30 text-status-danger text-xs rounded-md flex items-center gap-2"
        >
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="bg-warm-surface border border-warm-border rounded-xl p-3 px-4 flex flex-wrap items-center justify-between gap-2 shadow-sm flex-shrink-0">
        <div className="flex items-center gap-3">
          <button
            type="button"
            aria-label="Back to documents"
            onClick={() => navigate('/app/documents')}
            className="p-1.5 hover:bg-warm-bg border border-warm-border rounded text-warm-text"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <div>
            <h2 className="text-sm font-bold text-warm-text truncate max-w-xs sm:max-w-md">
              {document.title}
            </h2>
            <div className="flex items-center gap-2 text-[11px] text-warm-muted">
              <span className="font-mono">{document.filename}</span>
              <span>•</span>
              <span className="font-semibold text-olive">{document.category}</span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1.5 bg-warm-bg border border-warm-border rounded px-2 py-1 text-xs">
            <button
              type="button"
              aria-label="Previous page"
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
              type="button"
              aria-label="Next page"
              onClick={() => setCurrentPage((p) => Math.min(document.page_count || 1, p + 1))}
              disabled={currentPage >= (document.page_count || 1)}
              className="p-0.5 hover:text-olive disabled:opacity-30"
            >
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <select
            aria-label="Summary detail level"
            value={detailLevel}
            onChange={(e) => setDetailLevel(e.target.value as 'EXECUTIVE' | 'DETAILED' | 'BULLETS')}
            className="px-2 py-1.5 bg-warm-bg border border-warm-border rounded text-xs text-warm-text"
          >
            <option value="EXECUTIVE">Executive</option>
            <option value="DETAILED">Detailed</option>
            <option value="BULLETS">Bullets</option>
          </select>

          <button
            type="button"
            onClick={handleSummarize}
            disabled={isSummarizing}
            className="px-3 py-1.5 bg-olive text-white rounded text-xs font-medium hover:bg-olive-hover flex items-center gap-1.5 disabled:opacity-50"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>{isSummarizing ? 'Summarizing...' : 'Summarize'}</span>
          </button>

          <button
            type="button"
            onClick={handleDownload}
            aria-label="Download original file"
            className="p-1.5 hover:bg-warm-bg border border-warm-border rounded text-warm-text"
            title="Download Original File"
          >
            <Download className="w-4 h-4" />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 flex-1 min-h-0">
        <div className="lg:col-span-2 bg-warm-surface border border-warm-border rounded-xl p-6 shadow-sm overflow-y-auto space-y-6">
          {summaryData && (
            <div className="bg-olive-light/50 border border-olive/20 rounded-lg p-4 space-y-3 text-xs">
              <div className="flex items-center gap-1.5 text-olive font-semibold">
                <FileCheck className="w-4 h-4" />
                <span>Executive Summary</span>
              </div>
              <p className="text-warm-text leading-relaxed whitespace-pre-line">
                {summaryData.executive_summary}
              </p>
              {summaryData.key_points.length > 0 && (
                <div className="space-y-1.5 pt-2 border-t border-olive/20">
                  <p className="font-semibold text-warm-text">Key Points</p>
                  <ul className="space-y-1 list-disc list-inside text-warm-text">
                    {summaryData.key_points.map((kp, i) => (
                      <li key={i}>
                        <span className="font-semibold">{kp.title}:</span> {kp.description}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {summaryData.risks_and_obligations.length > 0 && (
                <div className="space-y-1 pt-2 border-t border-olive/20">
                  <p className="font-semibold text-terracotta">Risks &amp; Obligations</p>
                  <ul className="space-y-1 list-disc list-inside text-warm-muted">
                    {summaryData.risks_and_obligations.map((r, i) => (
                      <li key={i}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          <div className="space-y-4">
            <h3 className="text-xs font-bold text-warm-muted uppercase tracking-wider border-b border-warm-border pb-2 flex items-center justify-between">
              <span>Parsed Text &amp; Structural Chunks — Page {currentPage}</span>
              <span className="font-mono text-[10px]">{visibleChunks.length} chunks</span>
            </h3>
            {visibleChunks.length === 0 ? (
              <div className="py-8 text-center text-xs text-warm-muted">
                No text chunks recorded for page {currentPage}.
              </div>
            ) : (
              visibleChunks.map((chunk) => (
                <div
                  key={chunk.id}
                  className="bg-warm-bg border border-warm-border rounded-lg p-4 space-y-2 text-xs"
                >
                  <div className="flex justify-between items-center text-warm-muted border-b border-warm-border/60 pb-1.5">
                    <span className="font-semibold text-warm-text text-[11px]">
                      {chunk.section_title || 'Section Header'}
                    </span>
                    <span className="font-mono text-[10px]">Chunk #{chunk.chunk_index}</span>
                  </div>
                  <p className="text-warm-text leading-relaxed font-mono whitespace-pre-wrap">
                    {chunk.content}
                  </p>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-5 overflow-y-auto text-xs">
          <div>
            <h3 className="font-bold text-warm-text text-sm mb-3 border-b border-warm-border pb-2">
              Document Intelligence
            </h3>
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
                <span className="text-status-success font-semibold">
                  {Math.round(document.classification_confidence * 100)}%
                </span>
              </div>
            </div>
          </div>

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
                  <span className="text-[10px] font-mono">
                    {new Date(ver.created_at).toLocaleDateString()}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
