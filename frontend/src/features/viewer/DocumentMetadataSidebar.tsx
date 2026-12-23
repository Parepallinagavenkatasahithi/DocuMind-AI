import React from 'react';
import { Clock, FileText } from 'lucide-react';
import { DocumentItem } from '../../types';

interface DocumentMetadataSidebarProps {
  document: DocumentItem;
}

export const DocumentMetadataSidebar: React.FC<DocumentMetadataSidebarProps> = ({ document }) => (
  <aside className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-5 overflow-y-auto text-xs">
    <div>
      <h3 className="font-bold text-warm-text text-sm mb-3 border-b border-warm-border pb-2 flex items-center gap-2">
        <FileText className="w-4 h-4 text-olive" />
        <span>Document Metadata</span>
      </h3>
      <dl className="space-y-2 text-warm-muted">
        <div className="flex justify-between py-1 border-b border-warm-border/40">
          <dt>Format</dt>
          <dd className="font-mono text-warm-text font-semibold">{document.file_type}</dd>
        </div>
        <div className="flex justify-between py-1 border-b border-warm-border/40">
          <dt>Category</dt>
          <dd className="text-olive font-semibold">{document.category}</dd>
        </div>
        <div className="flex justify-between py-1 border-b border-warm-border/40">
          <dt>Pages</dt>
          <dd className="text-warm-text font-semibold">{document.page_count}</dd>
        </div>
        <div className="flex justify-between py-1 border-b border-warm-border/40">
          <dt>Chunks</dt>
          <dd className="text-warm-text font-semibold">{document.chunk_count}</dd>
        </div>
        <div className="flex justify-between py-1 border-b border-warm-border/40">
          <dt>Size</dt>
          <dd className="font-mono text-warm-text">{Math.round(document.file_size_bytes / 1024)} KB</dd>
        </div>
        <div className="flex justify-between py-1">
          <dt>SHA-256</dt>
          <dd className="font-mono text-[10px] text-warm-text truncate max-w-[120px]" title={document.file_hash}>
            {document.file_hash}
          </dd>
        </div>
      </dl>
    </div>

    {document.versions && document.versions.length > 0 && (
      <div>
        <h4 className="font-bold text-warm-text mb-2 flex items-center gap-1.5">
          <Clock className="w-3.5 h-3.5 text-warm-muted" />
          <span>Versions ({document.versions.length})</span>
        </h4>
        <ul className="space-y-1.5">
          {document.versions.map((ver) => (
            <li
              key={ver.id}
              className="p-2 rounded border border-warm-border bg-warm-bg flex justify-between items-center"
            >
              <span className="truncate">v{ver.version_number} — {ver.change_summary || 'Uploaded'}</span>
              <span className="text-[10px] font-mono text-warm-muted">
                {new Date(ver.created_at).toLocaleDateString()}
              </span>
            </li>
          ))}
        </ul>
      </div>
    )}
  </aside>
);
