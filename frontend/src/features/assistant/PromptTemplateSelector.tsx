import React from 'react';
import { Sparkles } from 'lucide-react';

interface PromptTemplateSelectorProps {
  onSelect: (prompt: string) => void;
}

const TEMPLATES = [
  { label: 'Executive Summary', prompt: 'Summarize the key points across my uploaded documents.' },
  { label: 'Key Risks & Clauses', prompt: 'What are the main risks, penalties, and termination clauses?' },
  { label: 'Important Dates', prompt: 'List all deadlines, effective dates, and renewal dates mentioned.' },
  { label: 'Policy Entitlements', prompt: 'What employee leave or benefit entitlements are specified?' },
];

export const PromptTemplateSelector: React.FC<PromptTemplateSelectorProps> = ({ onSelect }) => (
  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
    {TEMPLATES.map((tpl) => (
      <button
        key={tpl.label}
        type="button"
        onClick={() => onSelect(tpl.prompt)}
        className="text-left p-3 rounded-lg bg-warm-bg border border-warm-border hover:border-olive transition-colors space-y-1"
      >
        <span className="font-semibold text-warm-text flex items-center gap-1.5">
          <Sparkles className="w-3 h-3 text-terracotta" aria-hidden="true" />
          {tpl.label}
        </span>
        <p className="text-[11px] text-warm-muted line-clamp-2">{tpl.prompt}</p>
      </button>
    ))}
  </div>
);
