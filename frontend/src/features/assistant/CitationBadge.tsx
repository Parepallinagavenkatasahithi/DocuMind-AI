import React from 'react';
import { FileText } from 'lucide-react';
import { Citation } from '../../types';

interface CitationBadgeProps {
  citation: Citation;
  active?: boolean;
  onClick: (citation: Citation) => void;
}

export const CitationBadge: React.FC<CitationBadgeProps> = ({ citation, active, onClick }) => (
  <button
    type="button"
    onClick={() => onClick(citation)}
    aria-label={`Citation ${citation.citation_number}: ${citation.document_title}, page ${citation.page_number || 1}`}
    className={`px-2 py-0.5 rounded text-[10px] font-semibold border inline-flex items-center gap-1 transition-colors ${
      active
        ? 'bg-olive text-white border-olive'
        : 'bg-warm-surface border-warm-border text-olive hover:border-olive'
    }`}
  >
    <FileText className="w-3 h-3" aria-hidden="true" />
    <span>
      [{citation.citation_number}] {citation.document_title} (p. {citation.page_number || 1})
    </span>
  </button>
);
