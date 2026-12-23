import React, { useEffect, useState } from 'react';
import { FileBarChart, Plus, Trash2, AlertCircle } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { useAuth } from '../../store/AuthContext';

interface ReportItem {
  id: string;
  title: string;
  report_type: string;
  data_summary: { document_count?: number; total_storage_bytes?: number };
  created_at: string;
}

export const ReportsPage: React.FC = () => {
  const { activeWorkspace } = useAuth();
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [title, setTitle] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadReports = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await apiRequest<ReportItem[]>('/reports');
      setReports(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Reports API unavailable.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReports();
  }, [activeWorkspace?.id]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setError('');
    try {
      await apiRequest('/reports/generate', {
        method: 'POST',
        body: JSON.stringify({ title: title.trim(), report_type: 'WORKSPACE_SUMMARY' }),
      });
      setTitle('');
      loadReports();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed generating report.');
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await apiRequest(`/reports/${id}`, { method: 'DELETE' });
      loadReports();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed deleting report.');
    }
  };

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Workspace Reports</h1>
        <p className="text-xs text-warm-muted mt-0.5">
          Generate and review compliance and document inventory snapshots
        </p>
      </div>

      {error && (
        <div role="alert" className="p-3 bg-status-danger/10 border border-status-danger/30 text-status-danger rounded-md text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleGenerate} className="flex gap-2 bg-warm-surface border border-warm-border rounded-xl p-4">
        <input
          type="text"
          aria-label="Report title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Report title (e.g. Q4 Inventory Summary)"
          className="flex-1 px-3 py-2 text-xs bg-warm-bg border border-warm-border rounded-md text-warm-text"
        />
        <button type="submit" disabled={!title.trim()} className="px-4 py-2 bg-olive text-white rounded-md text-xs font-medium inline-flex items-center gap-1.5 disabled:opacity-50">
          <Plus className="w-3.5 h-3.5" />
          Generate
        </button>
      </form>

      {loading ? (
        <div className="py-8 text-center text-xs text-warm-muted">Loading reports...</div>
      ) : reports.length === 0 ? (
        <div className="py-10 text-center text-xs text-warm-muted bg-warm-surface border border-dashed border-warm-border rounded-xl">
          No generated reports yet.
        </div>
      ) : (
        <div className="space-y-3">
          {reports.map((r) => (
            <div key={r.id} className="bg-warm-surface border border-warm-border rounded-xl p-4 flex justify-between items-center text-xs">
              <div className="flex items-center gap-3">
                <FileBarChart className="w-5 h-5 text-olive" />
                <div>
                  <p className="font-bold text-warm-text">{r.title}</p>
                  <p className="text-[11px] text-warm-muted">
                    {r.report_type} • {r.data_summary?.document_count ?? 0} docs •{' '}
                    {new Date(r.created_at).toLocaleDateString()}
                  </p>
                </div>
              </div>
              <button type="button" aria-label={`Delete ${r.title}`} onClick={() => handleDelete(r.id)} className="p-1.5 text-warm-muted hover:text-status-danger">
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
