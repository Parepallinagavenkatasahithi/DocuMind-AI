import React from 'react';
import { Filter, RotateCcw, Search } from 'lucide-react';
import { DocumentCategory, DocumentFileType } from '../../types';

interface DocumentFiltersProps {
  query: string;
  category: DocumentCategory | 'ALL';
  fileType: DocumentFileType | 'ALL';
  onQueryChange: (q: string) => void;
  onCategoryChange: (c: DocumentCategory | 'ALL') => void;
  onFileTypeChange: (ft: DocumentFileType | 'ALL') => void;
  onReset: () => void;
}

const CATEGORIES: Array<DocumentCategory | 'ALL'> = [
  'ALL',
  'HR',
  'LEGAL',
  'FINANCE',
  'ENGINEERING',
  'RESEARCH',
  'SALES',
  'OPERATIONS',
  'OTHER',
];

const FILE_TYPES: Array<DocumentFileType | 'ALL'> = ['ALL', 'PDF', 'DOCX', 'TXT', 'XLSX', 'CSV'];

export const DocumentFilters: React.FC<DocumentFiltersProps> = ({
  query,
  category,
  fileType,
  onQueryChange,
  onCategoryChange,
  onFileTypeChange,
  onReset,
}) => (
  <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm flex flex-wrap items-center gap-3 text-xs">
    <div className="relative flex-1 min-w-[200px]">
      <Search className="w-3.5 h-3.5 text-warm-muted absolute left-3 top-2.5" aria-hidden="true" />
      <input
        type="search"
        aria-label="Filter documents by name"
        value={query}
        onChange={(e) => onQueryChange(e.target.value)}
        placeholder="Filter by title or filename..."
        className="w-full pl-8 pr-3 py-1.5 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text"
      />
    </div>

    <div className="flex items-center gap-1.5">
      <Filter className="w-3.5 h-3.5 text-warm-muted" aria-hidden="true" />
      <select
        aria-label="Filter by category"
        value={category}
        onChange={(e) => onCategoryChange(e.target.value as DocumentCategory | 'ALL')}
        className="px-2.5 py-1.5 bg-warm-bg border border-warm-border rounded-md text-warm-text"
      >
        {CATEGORIES.map((cat) => (
          <option key={cat} value={cat}>
            {cat === 'ALL' ? 'All categories' : cat}
          </option>
        ))}
      </select>
    </div>

    <select
      aria-label="Filter by file type"
      value={fileType}
      onChange={(e) => onFileTypeChange(e.target.value as DocumentFileType | 'ALL')}
      className="px-2.5 py-1.5 bg-warm-bg border border-warm-border rounded-md text-warm-text"
    >
      {FILE_TYPES.map((ft) => (
        <option key={ft} value={ft}>
          {ft === 'ALL' ? 'All formats' : ft}
        </option>
      ))}
    </select>

    <button
      type="button"
      onClick={onReset}
      className="px-2.5 py-1.5 bg-warm-bg border border-warm-border rounded-md text-warm-muted hover:text-warm-text inline-flex items-center gap-1"
    >
      <RotateCcw className="w-3 h-3" aria-hidden="true" />
      <span>Reset</span>
    </button>
  </div>
);
