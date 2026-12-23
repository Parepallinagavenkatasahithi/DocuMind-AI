import React, { useEffect, useState } from 'react';
import { GitCompare, AlertCircle } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { useAuth } from '../../store/AuthContext';
import { CompareResponse, DocumentItem } from '../../types';

type DiffFilter = 'ALL' | 'MATCH' | 'DIFFERENCE' | 'ADDED' | 'REMOVED';

export const ComparePage: React.FC = () => {
  const { activeWorkspace } = useAuth();
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [docAId, setDocAId] = useState('');
  const [docBId, setDocBId] = useState('');
  const [diffFilter, setDiffFilter] = useState<DiffFilter>('ALL');
  const [comparisonResult, setComparisonResult] = useState<CompareResponse | null>(null);
  const [error, setError] = useState('');
  const [isComparing, setIsComparing] = useState(false);

  useEffect(() => {
    setError('');
    apiRequest<DocumentItem[]>('/documents')
      .then((data) => {
        setDocuments(data);
        if (data.length >= 2) {
          setDocAId(data[0].id);
          setDocBId(data[1].id);
        } else {
          setDocAId('');
          setDocBId('');
        }
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed loading documents.'));
  }, [activeWorkspace?.id]);

  const handleCompare = async () => {
    if (!docAId || !docBId) return;
    setIsComparing(true);
    setError('');
    try {
      const res = await apiRequest<CompareResponse>('/intelligence/compare', {
        method: 'POST',
        body: JSON.stringify({ document_a_id: docAId, document_b_id: docBId }),
      });
      setComparisonResult(res);
      setDiffFilter('ALL');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Comparison failed.');
    } finally {
      setIsComparing(false);
    }
  };

  const filteredComparisons =
    comparisonResult?.comparisons.filter((c) => diffFilter === 'ALL' || c.status === diffFilter) || [];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">
          Multi-Document Comparison Workspace
        </h1>
        <p className="text-xs text-warm-muted mt-0.5">
          Side-by-side clause diffing, added/removed obligations, and similarity scoring
        </p>
      </div>

      {error && (
        <div role="alert" className="p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {documents.length < 2 ? (
        <div className="p-6 bg-warm-surface border border-dashed border-warm-border rounded-xl text-xs text-warm-muted text-center">
          Upload at least two documents to run a side-by-side comparison.
        </div>
      ) : (
        <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label htmlFor="compare-a" className="block text-xs font-semibold text-warm-text mb-1">
                Document A (Baseline)
              </label>
              <select
                id="compare-a"
                value={docAId}
                onChange={(e) => setDocAId(e.target.value)}
                className="w-full px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md text-warm-text font-medium"
              >
                {documents.map((d) => (
                  <option key={d.id} value={d.id}>{d.title} ({d.file_type})</option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="compare-b" className="block text-xs font-semibold text-warm-text mb-1">
                Document B (Target)
              </label>
              <select
                id="compare-b"
                value={docBId}
                onChange={(e) => setDocBId(e.target.value)}
                className="w-full px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md text-warm-text font-medium"
              >
                {documents.map((d) => (
                  <option key={d.id} value={d.id}>{d.title} ({d.file_type})</option>
                ))}
              </select>
            </div>
          </div>

          <button
            type="button"
            onClick={handleCompare}
            disabled={isComparing || !docAId || !docBId || docAId === docBId}
            className="px-6 py-2.5 bg-olive text-white rounded-md text-xs font-medium hover:bg-olive-hover flex items-center gap-2 disabled:opacity-50"
          >
            <GitCompare className="w-4 h-4" />
            <span>{isComparing ? 'Diffing documents...' : 'Compare Side-by-Side'}</span>
          </button>
        </div>
      )}

      {comparisonResult && (
        <div className="space-y-4">
          <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-3 text-xs">
            <div className="flex flex-wrap justify-between items-center gap-2 border-b border-warm-border pb-2">
              <span className="font-bold text-warm-text text-sm">Comparison Summary</span>
              <span className="text-olive font-bold">
                Similarity Score: {Math.round(comparisonResult.similarity_score * 100)}%
              </span>
            </div>
            <p className="text-warm-text leading-relaxed">{comparisonResult.summary_of_differences}</p>
            <div className="flex flex-wrap gap-1.5 pt-1">
              {(['ALL', 'MATCH', 'DIFFERENCE', 'ADDED', 'REMOVED'] as DiffFilter[]).map((f) => (
                <button
                  key={f}
                  type="button"
                  onClick={() => setDiffFilter(f)}
                  className={`px-2.5 py-1 rounded text-[11px] font-medium border ${
                    diffFilter === f
                      ? 'bg-olive text-white border-olive'
                      : 'bg-warm-bg border-warm-border text-warm-text'
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-3">
            {filteredComparisons.map((item, idx) => (
              <div key={`${item.topic}-${idx}`} className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-3 text-xs">
                <div className="flex justify-between items-center border-b border-warm-border/60 pb-2">
                  <span className="font-bold text-warm-text">{item.topic}</span>
                  <span className="px-2 py-0.5 rounded font-semibold bg-warm-bg border border-warm-border text-[10px]">
                    {item.status}
                  </span>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="bg-warm-bg p-3 rounded-md border border-warm-border/60 space-y-1">
                    <span className="text-[10px] font-bold text-warm-muted uppercase">
                      Doc A: {comparisonResult.document_a_title}
                    </span>
                    <p className="text-warm-text leading-relaxed font-mono text-[11px]">
                      {item.doc_a_content}
                    </p>
                  </div>
                  <div className="bg-warm-bg p-3 rounded-md border border-warm-border/60 space-y-1">
                    <span className="text-[10px] font-bold text-warm-muted uppercase">
                      Doc B: {comparisonResult.document_b_title}
                    </span>
                    <p className="text-warm-text leading-relaxed font-mono text-[11px]">
                      {item.doc_b_content}
                    </p>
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
