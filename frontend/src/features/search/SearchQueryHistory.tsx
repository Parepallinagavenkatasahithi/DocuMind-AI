import React from 'react';
import { Clock, Search } from 'lucide-react';

export interface SearchHistoryEntry {
  id: string;
  query_text: string;
  search_type: string;
  results_count: number;
  latency_ms: number;
  created_at: string;
}

interface SearchQueryHistoryProps {
  entries: SearchHistoryEntry[];
  onRerun: (query: string) => void;
}

export const SearchQueryHistory: React.FC<SearchQueryHistoryProps> = ({ entries, onRerun }) => (
  <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-3 text-xs">
    <h3 className="font-bold text-warm-text flex items-center gap-1.5 border-b border-warm-border pb-2">
      <Clock className="w-3.5 h-3.5 text-olive" aria-hidden="true" />
      <span>Recent Searches</span>
    </h3>
    {entries.length === 0 ? (
      <p className="text-warm-muted text-[11px]">No search history yet.</p>
    ) : (
      <ul className="space-y-1.5">
        {entries.map((item) => (
          <li key={item.id}>
            <button
              type="button"
              onClick={() => onRerun(item.query_text)}
              className="w-full text-left p-2 rounded-md bg-warm-bg border border-warm-border hover:border-olive flex items-center justify-between gap-2"
            >
              <span className="inline-flex items-center gap-1.5 truncate font-medium text-warm-text">
                <Search className="w-3 h-3 text-warm-muted flex-shrink-0" aria-hidden="true" />
                <span className="truncate">{item.query_text}</span>
              </span>
              <span className="text-[10px] font-mono text-warm-muted flex-shrink-0">
                {item.results_count} hits • {item.latency_ms}ms
              </span>
            </button>
          </li>
        ))}
      </ul>
    )}
  </div>
);
