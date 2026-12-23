import React, { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { Search, FileText, AlertCircle } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { SearchResponse, SearchResultItem } from '../../types';

export const SearchPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const initialQ = searchParams.get('q') || '';

  const [query, setQuery] = useState(initialQ);
  const [mode, setMode] = useState<'HYBRID' | 'KEYWORD' | 'VECTOR'>('HYBRID');
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [totalResults, setTotalResults] = useState(0);
  const [latencyMs, setLatencyMs] = useState(0);
  const [hasSearched, setHasSearched] = useState(false);
  const [error, setError] = useState('');
  const [isSearching, setIsSearching] = useState(false);

  const executeSearch = async (q: string, searchType = mode) => {
    const trimmed = q.trim();
    if (!trimmed) return;
    setIsSearching(true);
    setError('');
    setHasSearched(true);
    setSearchParams({ q: trimmed });
    try {
      const res = await apiRequest<SearchResponse>('/search', {
        method: 'POST',
        body: JSON.stringify({ query: trimmed, top_k: 10, search_type: searchType }),
      });
      setResults(res.results || []);
      setTotalResults(res.total_results);
      setLatencyMs(res.latency_ms);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search request failed.');
      setResults([]);
      setTotalResults(0);
    } finally {
      setIsSearching(false);
    }
  };

  useEffect(() => {
    if (initialQ) {
      setQuery(initialQ);
      executeSearch(initialQ);
    }
  }, [initialQ]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Hybrid Document Search</h1>
        <p className="text-xs text-warm-muted mt-0.5">
          BM25 Keyword + Vector Cosine Reciprocal Rank Fusion Search
        </p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          executeSearch(query);
        }}
        className="flex flex-wrap gap-2"
      >
        <div className="relative flex-1 min-w-[220px]">
          <Search className="absolute left-3.5 top-3 w-4 h-4 text-warm-muted" aria-hidden="true" />
          <input
            type="search"
            aria-label="Search documents"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search clauses, dates, policy terms, financial metrics..."
            className="w-full pl-10 pr-4 py-2.5 text-sm bg-warm-surface border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
          />
        </div>
        <select
          aria-label="Search mode"
          value={mode}
          onChange={(e) => setMode(e.target.value as 'HYBRID' | 'KEYWORD' | 'VECTOR')}
          className="px-3 py-2.5 text-xs bg-warm-surface border border-warm-border rounded-md text-warm-text font-medium"
        >
          <option value="HYBRID">Hybrid</option>
          <option value="KEYWORD">Keyword (BM25)</option>
          <option value="VECTOR">Vector</option>
        </select>
        <button
          type="submit"
          disabled={isSearching || !query.trim()}
          className="px-6 py-2.5 bg-olive text-white rounded-md text-sm font-medium hover:bg-olive-hover flex items-center gap-2 disabled:opacity-50"
        >
          <Search className="w-4 h-4" />
          <span>{isSearching ? 'Searching...' : 'Search'}</span>
        </button>
      </form>

      {error && (
        <div
          role="alert"
          className="p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md text-xs flex items-center gap-2"
        >
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {hasSearched && !isSearching && !error && (
        <div className="flex justify-between items-center text-xs text-warm-muted border-b border-warm-border pb-2">
          <span>
            {totalResults === 0
              ? 'No matching passages found.'
              : `Found ${totalResults} matching evidence passages`}
          </span>
          <span className="font-mono">{latencyMs} ms latency</span>
        </div>
      )}

      <div className="space-y-4">
        {results.map((item) => (
          <div
            key={item.chunk_id}
            role="button"
            tabIndex={0}
            onClick={() =>
              navigate(`/app/documents/${item.document_id}?page=${item.page_number || 1}`)
            }
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                navigate(`/app/documents/${item.document_id}?page=${item.page_number || 1}`);
              }
            }}
            className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm hover:border-olive transition-colors cursor-pointer space-y-2"
          >
            <div className="flex justify-between items-center text-xs">
              <div className="flex items-center gap-2">
                <FileText className="w-4 h-4 text-olive" />
                <span className="font-bold text-warm-text">{item.document_title}</span>
                <span className="text-[10px] bg-warm-bg border border-warm-border rounded px-1.5 py-0.5 text-warm-muted">
                  Page {item.page_number || 1} • {item.section_title || 'Section'}
                </span>
              </div>
              <span className="text-[11px] font-mono text-status-success font-semibold">
                Score: {item.relevance_score.toFixed(3)}
              </span>
            </div>
            <p className="text-xs text-warm-text font-mono leading-relaxed bg-warm-bg p-3 rounded-md border border-warm-border/60">
              "{item.snippet}"
            </p>
            {item.matched_terms && item.matched_terms.length > 0 && (
              <div className="flex flex-wrap items-center gap-1.5 text-[10px] text-warm-muted">
                <span>Matched Terms:</span>
                {item.matched_terms.map((t) => (
                  <span
                    key={t}
                    className="bg-olive-light text-olive font-semibold px-1.5 py-0.5 rounded"
                  >
                    {t}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
