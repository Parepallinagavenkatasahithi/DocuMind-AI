import React from 'react';
import { Settings as SettingsIcon, Shield, Sliders, Database, Bell } from 'lucide-react';
import { useAuth } from '../../store/AuthContext';

export const SettingsPage: React.FC = () => {
  const { activeWorkspace } = useAuth();

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Workspace Settings</h1>
        <p className="text-xs text-warm-muted mt-0.5">Manage search parameters, storage quotas, and security defaults</p>
      </div>

      <div className="bg-warm-surface border border-warm-border rounded-xl p-6 shadow-sm space-y-6 text-xs">
        <div>
          <h3 className="font-bold text-warm-text text-sm mb-3 border-b border-warm-border pb-2 flex items-center gap-2">
            <Sliders className="w-4 h-4 text-olive" />
            <span>Search & Vector RAG Settings</span>
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block font-medium text-warm-text mb-1">Vector Search Top K</label>
              <input
                type="number"
                defaultValue={5}
                className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text font-mono"
              />
            </div>
            <div>
              <label className="block font-medium text-warm-text mb-1">Hybrid Retrieval Weight (Vector vs Keyword)</label>
              <input
                type="number"
                step={0.1}
                defaultValue={0.5}
                className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive text-warm-text font-mono"
              />
            </div>
          </div>
        </div>

        <div>
          <h3 className="font-bold text-warm-text text-sm mb-3 border-b border-warm-border pb-2 flex items-center gap-2">
            <Shield className="w-4 h-4 text-terracotta" />
            <span>Zero-Hallucination & Citation Verification</span>
          </h3>
          <div className="space-y-3">
            <label className="flex items-center gap-2 font-medium text-warm-text cursor-pointer">
              <input type="checkbox" defaultChecked className="rounded border-warm-border text-olive focus:ring-0" />
              <span>Enforce Zero-Hallucination Citation Validation before rendering AI answers</span>
            </label>
            <label className="flex items-center gap-2 font-medium text-warm-text cursor-pointer">
              <input type="checkbox" defaultChecked className="rounded border-warm-border text-olive focus:ring-0" />
              <span>Scan uploaded document text for prompt injection and instruction overrides</span>
            </label>
          </div>
        </div>

        <div className="pt-2 flex justify-end">
          <button
            onClick={() => alert('Workspace settings saved successfully.')}
            className="px-5 py-2.5 bg-olive text-white rounded-md font-medium text-xs hover:bg-olive-hover transition-colors"
          >
            Save Preferences
          </button>
        </div>
      </div>
    </div>
  );
};
