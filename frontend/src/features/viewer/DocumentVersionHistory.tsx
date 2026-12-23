import React from 'react';
import { Clock, Download } from 'lucide-react';
import { DocumentVersion } from '../../types';

interface DocumentVersionHistoryProps {
  versions: DocumentVersion[];
  currentVersionNumber: number;
  onDownloadVersion: (versionNumber: number, filename: string) => void;
}

export const DocumentVersionHistory: React.FC<DocumentVersionHistoryProps> = ({
  versions,
  currentVersionNumber,
  onDownloadVersion,
}) => (
  <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-3 text-xs">
    <h4 className="font-bold text-warm-text flex items-center gap-1.5 border-b border-warm-border pb-2">
      <Clock className="w-4 h-4 text-olive" />
      <span>Version History ({versions.length})</span>
    </h4>
    {versions.length === 0 ? (
      <p className="text-warm-muted">No versions recorded.</p>
    ) : (
      <ul className="space-y-2">
        {versions.map((ver) => (
          <li
            key={ver.id}
            className={`p-2.5 rounded-md border flex items-center justify-between gap-2 ${
              ver.version_number === currentVersionNumber
                ? 'bg-olive-light border-olive/30 text-olive font-semibold'
                : 'bg-warm-bg border-warm-border text-warm-text'
            }`}
          >
            <div className="min-w-0">
              <p className="truncate">v{ver.version_number} — {ver.change_summary || 'Upload'}</p>
              <p className="text-[10px] font-mono text-warm-muted">
                {new Date(ver.created_at).toLocaleDateString()} • {Math.round(ver.file_size_bytes / 1024)} KB
              </p>
            </div>
            <button
              type="button"
              aria-label={`Download version ${ver.version_number}`}
              onClick={() => onDownloadVersion(ver.version_number, ver.filename)}
              className="p-1.5 border border-warm-border rounded bg-warm-surface text-warm-text hover:border-olive"
            >
              <Download className="w-3.5 h-3.5" />
            </button>
          </li>
        ))}
      </ul>
    )}
  </div>
);
