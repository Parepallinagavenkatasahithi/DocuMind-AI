import React from 'react';
import { ArrowUpDown, Eye, Trash2, FileText } from 'lucide-react';
import { DocumentItem } from '../../types';

export type SortKey = 'title' | 'file_size_bytes' | 'created_at' | 'status';

interface DocumentTableProps {
  documents: DocumentItem[];
  sortKey: SortKey;
  onSort: (key: SortKey) => void;
  onOpen: (id: string) => void;
  onDelete: (id: string, title: string) => void;
}

export const DocumentTable: React.FC<DocumentTableProps> = ({
  documents,
  sortKey,
  onSort,
  onOpen,
  onDelete,
}) => (
  <div className="bg-warm-surface border border-warm-border rounded-xl shadow-sm overflow-x-auto">
    <table className="w-full text-left text-xs border-collapse">
      <thead>
        <tr className="bg-warm-bg border-b border-warm-border text-warm-muted font-medium">
          <th scope="col" className="py-3 px-4">
            <button type="button" onClick={() => onSort('title')} className="inline-flex items-center gap-1 hover:text-warm-text">
              Title <ArrowUpDown className={`w-3 h-3 ${sortKey === 'title' ? 'text-olive' : ''}`} />
            </button>
          </th>
          <th scope="col" className="py-3 px-4">Category</th>
          <th scope="col" className="py-3 px-4">
            <button type="button" onClick={() => onSort('file_size_bytes')} className="inline-flex items-center gap-1 hover:text-warm-text">
              Size <ArrowUpDown className={`w-3 h-3 ${sortKey === 'file_size_bytes' ? 'text-olive' : ''}`} />
            </button>
          </th>
          <th scope="col" className="py-3 px-4">
            <button type="button" onClick={() => onSort('status')} className="inline-flex items-center gap-1 hover:text-warm-text">
              Status <ArrowUpDown className={`w-3 h-3 ${sortKey === 'status' ? 'text-olive' : ''}`} />
            </button>
          </th>
          <th scope="col" className="py-3 px-4">
            <button type="button" onClick={() => onSort('created_at')} className="inline-flex items-center gap-1 hover:text-warm-text">
              Uploaded <ArrowUpDown className={`w-3 h-3 ${sortKey === 'created_at' ? 'text-olive' : ''}`} />
            </button>
          </th>
          <th scope="col" className="py-3 px-4 text-right">Actions</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-warm-border/60">
        {documents.map((doc) => (
          <tr key={doc.id} className="hover:bg-warm-bg/50">
            <td className="py-3 px-4 font-medium text-warm-text">
              <div className="flex items-center gap-2">
                <FileText className="w-4 h-4 text-olive flex-shrink-0" />
                <span className="truncate max-w-[240px]">{doc.title}</span>
              </div>
            </td>
            <td className="py-3 px-4">{doc.category}</td>
            <td className="py-3 px-4 font-mono">{Math.round(doc.file_size_bytes / 1024)} KB</td>
            <td className="py-3 px-4 font-semibold">{doc.status}</td>
            <td className="py-3 px-4 font-mono text-warm-muted">
              {new Date(doc.created_at).toLocaleDateString()}
            </td>
            <td className="py-3 px-4 text-right space-x-1.5">
              <button type="button" onClick={() => onOpen(doc.id)} aria-label={`Open ${doc.title}`} className="p-1.5 border border-warm-border rounded hover:bg-warm-bg">
                <Eye className="w-3.5 h-3.5" />
              </button>
              <button type="button" onClick={() => onDelete(doc.id, doc.title)} aria-label={`Delete ${doc.title}`} className="p-1.5 border border-warm-border rounded text-status-danger hover:bg-status-danger/10">
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);
