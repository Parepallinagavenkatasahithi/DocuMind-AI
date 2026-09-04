import React, { useEffect, useState } from 'react';
import { GitCompare, FileText, ArrowRight, CheckCircle2, AlertTriangle, Plus, Minus } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { CompareResponse, DocumentItem } from '../../types';

export const ComparePage: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [docAId, setDocAId] = useState('');
  const [docBId, setDocBId] = useState('');
  const [comparisonResult, setComparisonResult] = useState<CompareResponse | null>(null);
  const [isComparing, setIsComparing] = useState(false);

  useEffect(() => {
    const fetchDocs = async () => {
      try {
        const data = await apiRequest<DocumentItem[]>('/documents');
        setDocuments(data);
        if (data.length >= 2) {
          setDocAId(data[0].id);
          setDocBId(data[1].id);
        }
      } catch (err) {
        console.error('Failed loading documents for comparison:', err);
      }
    };
    fetchDocs();
  }, []);

  const handleCompare = async () => {
    if (!docAId || !docBId) return;
    setIsComparing(true);
    try {
      const res = await apiRequest<CompareResponse>('/intelligence/compare', {
        method: 'POST',
        body: JSON.stringify({ document_a_id: docAId, document_b_id: docBId }),
      });
      setComparisonResult(res);
    } catch (err: any) {
      alert(err.message || 'Comparison failed.');
    } finally {
      setIsComparing(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'MATCH':
        return <span className="bg-status-success/10 text-status-success px-2 py-0.5 rounded font-semibold border border-status-success/20">MATCH</span>;
      case 'DIFFERENCE':
        return <span className="bg-status-warning/10 text-status-warning px-2 py-0.5 rounded font-semibold border border-status-warning/20">DIFFERENCE</span>;
      case 'ADDED':
        return <span className="bg-olive-light text-olive px-2 py-0.5 rounded font-semibold border border-olive/20">ADDED IN B</span>;
      case 'REMOVED':
        return <span className="bg-terracotta-light text-terracotta px-2 py-0.5 rounded font-semibold border border-terracotta/20">REMOVED IN B</span>;
      default:
        return null;
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Multi-Document Comparison Workspace</h1>
        <p className="text-xs text-warm-muted mt-0.5">Side-by-side clause diffing, added/removed obligations, and metric comparisons</p>
      </div>

      {/* Selectors Bar */}
      <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-warm-text mb-1">Document A (Baseline)</label>
            <select
              value={docAId}
              onChange={(e) => setDocAId(e.target.value)}
              className="w-full px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text font-medium"
            >
              {documents.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.title} ({d.file_type})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-warm-text mb-1">Document B (Comparison Target)</label>
            <select
              value={docBId}
              onChange={(e) => setDocBId(e.target.value)}
              className="w-full px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text font-medium"
            >
              {documents.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.title} ({d.file_type})
                </option>
              ))}
            </select>
          </div>
        </div>

        <button
          onClick={handleCompare}
          disabled={isComparing || !docAId || !docBId || docAId === docBId}
          className="px-6 py-2.5 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover transition-colors flex items-center gap-2 disabled:opacity-50"
        >
          <GitCompare className="w-4 h-4" />
          <span>{isComparing ? 'Diffing documents...' : 'Compare Side-by-Side'}</span>
        </button>
      </div>

      {/* Comparison Results */}
      {comparisonResult && (
        <div className="space-y-4">
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-2 text-xs">
            <div className="flex justify-between items-center border-b border-warm-border pb-2">
              <span className="font-bold text-warm-text text-sm">Comparison Summary</span>
              <span className="text-olive font-bold text-xs">Similarity Score: {Math.round(comparisonResult.similarity_score * 100)}%</span>
            </div>
            <p className="text-warm-text leading-relaxed">{comparisonResult.summary_of_differences}</p>
          </div>

          {/* Clause Diffing List */}
          <div className="space-y-3">
            {comparisonResult.comparisons.map((item, idx) => (
              <div key={idx} className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-3 text-xs">
                <div className="flex justify-between items-center border-b border-warm-border/60 pb-2">
                  <span className="font-bold text-warm-text">{item.topic}</span>
                  {getStatusBadge(item.status)}
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="bg-warm-bg p-3 rounded-md border border-warm-border/60 space-y-1">
                    <span className="text-[10px] font-bold text-warm-muted uppercase">Doc A: {comparisonResult.document_a_title}</span>
                    <p className="text-warm-text leading-relaxed font-mono text-[11px]">{item.doc_a_content}</p>
                  </div>

                  <div className="bg-warm-bg p-3 rounded-md border border-warm-border/60 space-y-1">
                    <span className="text-[10px] font-bold text-warm-muted uppercase">Doc B: {comparisonResult.document_b_title}</span>
                    <p className="text-warm-text leading-relaxed font-mono text-[11px]">{item.doc_b_content}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
