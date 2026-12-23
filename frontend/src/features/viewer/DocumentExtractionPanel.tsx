import React, { useState } from 'react';
import { Sparkles, Plus, Trash2, AlertCircle } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { ExtractResponse } from '../../types';

interface DocumentExtractionPanelProps {
  documentId: string;
}

export const DocumentExtractionPanel: React.FC<DocumentExtractionPanelProps> = ({ documentId }) => {
  const [fields, setFields] = useState([
    { field_name: 'effective_date', field_description: 'Agreement effective date' },
    { field_name: 'contract_value', field_description: 'Total contract amount or price' },
  ]);
  const [result, setResult] = useState<ExtractResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const runExtraction = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await apiRequest<ExtractResponse>('/intelligence/extract', {
        method: 'POST',
        body: JSON.stringify({
          document_id: documentId,
          target_fields: fields.filter((f) => f.field_name.trim()),
        }),
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Structured extraction failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-3 text-xs">
      <div className="flex justify-between items-center border-b border-warm-border pb-2">
        <h3 className="font-bold text-warm-text flex items-center gap-1.5">
          <Sparkles className="w-4 h-4 text-terracotta" />
          <span>Structured Extraction</span>
        </h3>
        <button
          type="button"
          onClick={() => setFields((prev) => [...prev, { field_name: '', field_description: '' }])}
          className="px-2 py-1 border border-warm-border rounded bg-warm-bg inline-flex items-center gap-1"
        >
          <Plus className="w-3 h-3" /> Field
        </button>
      </div>

      {error && (
        <div role="alert" className="p-2 bg-status-danger/10 text-status-danger rounded flex items-center gap-1.5">
          <AlertCircle className="w-3.5 h-3.5" /> {error}
        </div>
      )}

      <div className="space-y-2">
        {fields.map((f, idx) => (
          <div key={idx} className="flex gap-2">
            <input
              type="text"
              placeholder="field_name"
              value={f.field_name}
              onChange={(e) =>
                setFields((prev) =>
                  prev.map((item, i) => (i === idx ? { ...item, field_name: e.target.value } : item))
                )
              }
              className="flex-1 px-2 py-1.5 bg-warm-bg border border-warm-border rounded font-mono"
            />
            <input
              type="text"
              placeholder="Description"
              value={f.field_description}
              onChange={(e) =>
                setFields((prev) =>
                  prev.map((item, i) =>
                    i === idx ? { ...item, field_description: e.target.value } : item
                  )
                )
              }
              className="flex-1 px-2 py-1.5 bg-warm-bg border border-warm-border rounded"
            />
            <button
              type="button"
              aria-label="Remove field"
              onClick={() => setFields((prev) => prev.filter((_, i) => i !== idx))}
              className="p-1.5 text-warm-muted hover:text-status-danger"
            >
              <Trash2 className="w-3.5 h-3.5" />
            </button>
          </div>
        ))}
      </div>

      <button
        type="button"
        onClick={runExtraction}
        disabled={loading}
        className="px-4 py-2 bg-olive text-white rounded-md font-medium hover:bg-olive-hover disabled:opacity-50"
      >
        {loading ? 'Extracting...' : 'Extract Fields'}
      </button>

      {result && (
        <div className="border-t border-warm-border pt-3 space-y-2">
          {result.extracted_fields.map((item) => (
            <div key={item.field_name} className="p-2 bg-warm-bg border border-warm-border rounded flex justify-between gap-2">
              <span className="font-mono font-semibold text-warm-text">{item.field_name}</span>
              <span className="text-warm-muted">{String(item.value)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
