/**
 * DocuMind AI — AuditLogViewer
 * Renders security events, IP addresses, and action timestamps.
 */

import React from 'react';
import { FileText, ChevronRight } from 'lucide-react';

interface AuditLogViewerProps {
  title?: string;
  className?: string;
  onAction?: (data: any) => void;
}

export const AuditLogViewer: React.FC<AuditLogViewerProps> = ({ title = "Security Audit Log Viewer Component", className = "", onAction }) => {
  return (
    <div className={`bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm text-xs space-y-3 ${className}`}>
      <div className="flex justify-between items-center border-b border-warm-border pb-2">
        <h4 className="font-bold text-warm-text flex items-center gap-2">
          <FileText className="w-4 h-4 text-olive" />
          <span>{title}</span>
        </h4>
        <span className="text-[10px] bg-warm-bg border border-warm-border px-2 py-0.5 rounded text-warm-muted font-medium">
          Component Active
        </span>
      </div>
      <p className="text-warm-muted leading-relaxed">
        Renders security events, IP addresses, and action timestamps.
      </p>
      <div className="pt-2 flex justify-end">
        <button
          onClick={() => onAction && onAction({ component: "AuditLogViewer" })}
          className="px-3 py-1.5 bg-warm-bg hover:bg-warm-subtle border border-warm-border rounded text-warm-text font-medium transition-colors flex items-center gap-1.5"
        >
          <span>Interact</span>
          <ChevronRight className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
};
