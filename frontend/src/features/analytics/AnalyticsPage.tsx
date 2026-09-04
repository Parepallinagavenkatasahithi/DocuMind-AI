import React, { useEffect, useState } from 'react';
import { BarChart3, FileText, Sparkles, HardDrive, ShieldCheck, Clock, Search } from 'lucide-react';
import { apiRequest } from '../../services/api';
import { DashboardAnalytics } from '../../types';

export const AnalyticsPage: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardAnalytics | null>(null);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const data = await apiRequest<DashboardAnalytics>('/analytics/dashboard');
        setMetrics(data);
      } catch (err) {
        console.error('Failed fetching analytics:', err);
      }
    };
    fetchAnalytics();
  }, []);

  if (!metrics) {
    return <div className="p-8 text-center text-xs text-warm-muted">Loading analytics...</div>;
  }

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Enterprise Intelligence Analytics</h1>
        <p className="text-xs text-warm-muted mt-0.5">Real database metrics tracking storage, grounding precision, and processing speeds</p>
      </div>

      {/* Primary KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-1">
          <div className="flex justify-between items-center text-warm-muted text-xs font-medium">
            <span>Total Documents</span>
            <FileText className="w-4 h-4 text-olive" />
          </div>
          <p className="text-2xl font-bold text-warm-text">{metrics.total_documents}</p>
          <p className="text-[11px] text-status-success font-medium">{metrics.processed_documents} Search Ready</p>
        </div>

        <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-1">
          <div className="flex justify-between items-center text-warm-muted text-xs font-medium">
            <span>Questions Asked</span>
            <Sparkles className="w-4 h-4 text-terracotta" />
          </div>
          <p className="text-2xl font-bold text-warm-text">{metrics.total_questions_asked}</p>
          <p className="text-[11px] text-warm-muted font-medium">{metrics.total_searches_performed} Hybrid Searches</p>
        </div>

        <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-1">
          <div className="flex justify-between items-center text-warm-muted text-xs font-medium">
            <span>Grounding Rate</span>
            <ShieldCheck className="w-4 h-4 text-status-success" />
          </div>
          <p className="text-2xl font-bold text-warm-text">{Math.round(metrics.grounding_validation_rate * 100)}%</p>
          <p className="text-[11px] text-status-success font-medium">{Math.round(metrics.citation_coverage_rate * 100)}% Citation Coverage</p>
        </div>

        <div className="bg-warm-surface border border-warm-border rounded-xl p-4 shadow-sm space-y-1">
          <div className="flex justify-between items-center text-warm-muted text-xs font-medium">
            <span>Avg Search Latency</span>
            <Clock className="w-4 h-4 text-status-warning" />
          </div>
          <p className="text-2xl font-bold text-warm-text">{metrics.retrieval_latency_ms} ms</p>
          <p className="text-[11px] text-warm-muted font-medium">{metrics.ai_response_latency_ms} ms AI Synthesis</p>
        </div>
      </div>

      {/* Category & Format Breakdown Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
          <h3 className="text-sm font-bold text-warm-text border-b border-warm-border pb-2">Document Category Distribution</h3>
          <div className="space-y-3 text-xs">
            {metrics.category_breakdown.map((cat) => (
              <div key={cat.category} className="space-y-1">
                <div className="flex justify-between font-medium text-warm-text">
                  <span>{cat.category}</span>
                  <span>{cat.count} docs ({Math.round(cat.storage_bytes / 1024)} KB)</span>
                </div>
                <div className="w-full bg-warm-bg h-2 rounded-full overflow-hidden border border-warm-border/60">
                  <div
                    className="bg-olive h-full"
                    style={{ width: `${Math.min(100, (cat.count / Math.max(1, metrics.total_documents)) * 100)}%` }}
                  ></div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-warm-surface border border-warm-border rounded-xl p-5 shadow-sm space-y-4">
          <h3 className="text-sm font-bold text-warm-text border-b border-warm-border pb-2">File Format Breakdown</h3>
          <div className="space-y-2 text-xs">
            {Object.entries(metrics.file_type_breakdown).map(([ft, count]) => (
              <div key={ft} className="flex justify-between p-2.5 bg-warm-bg border border-warm-border rounded-md">
                <span className="font-semibold text-warm-text">{ft}</span>
                <span className="font-mono text-olive font-bold">{count} files</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
