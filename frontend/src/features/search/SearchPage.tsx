import React, { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { Search, FileText, ArrowRight, Filter, Zap, Clock } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { SearchResponse, SearchResultItem } from '../../types';

export const SearchPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const initialQ = searchParams.get('q') || '';

  const [query, setQuery] = useState(initialQ);
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [totalResults, setTotalResults] = useState(0);
  const [latencyMs, setLatencyMs] = useState(0);
  const [isSearching, setIsSearching] = useState(false);

  const executeSearch = async (q: string) => {
    if (!q.trim()) return;
    setIsSearching(true);
    try {
      const res = await apiRequest<SearchResponse>('/search', {
        method: 'POST',
        body: JSON.stringify({ query: q, top_k: 10 }),
      });
      setResults(res.results || []);
      setTotalResults(res.total_results);
      setLatencyMs(res.latency_ms);
    } catch (err) {
      console.error('Search failed:', err);
    } finally {
      setIsSearching(false);
    }
  };

  useEffect(() => {
    if (initialQ) {
      executeSearch(initialQ);
    }
  }, [initialQ]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Hybrid Document Search</h1>
        <p className="text-xs text-warm-muted mt-0.5">BM25 Keyword + Vector Cosine Reciprocal Rank Fusion Search</p>
      </div>

      {/* Search Input Box */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          executeSearch(query);
        }}
        className="flex gap-2"
      >
        <div className="relative flex-1">
          <Search className="absolute left-3.5 top-3 w-4 h-4 text-warm-muted" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search clauses, dates, policy terms, financial metrics..."
            className="w-full pl-10 pr-4 py-2.5 text-sm bg-warm-surface border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
          />
        </div>
        <button
          type="submit"
          disabled={isSearching}
          className="px-6 py-2.5 bg-olive text-white rounded-md text-sm font-medium hover:bg-olive-hover transition-colors flex items-center gap-2"
        >
          <Search className="w-4 h-4" />
          <span>{isSearching ? 'Searching...' : 'Search'}</span>
        </button>
      </form>

      {/* Search Results Summary */}
      {totalResults > 0 && (
        <div className="flex justify-between items-center text-xs text-warm-muted border-b border-warm-border pb-2">
          <span>Found {totalResults} matching evidence passages</span>
          <span className="font-mono">{latencyMs} ms latency</span>
        </div>
      )}

      {/* Results List */}
      <div className="space-y-4">
        {results.map((item) => (
          <div
            key={item.chunk_id}
            onClick={() => navigate(`/app/documents/${item.document_id}`)}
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
              <div className="flex items-center gap-1.5 text-[10px] text-warm-muted">
                <span>Matched Terms:</span>
                {item.matched_terms.map((t) => (
                  <span key={t} className="bg-olive-light text-olive font-semibold px-1.5 py-0.5 rounded">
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
