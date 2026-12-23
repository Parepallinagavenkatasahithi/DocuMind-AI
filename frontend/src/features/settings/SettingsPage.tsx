import React, { useState } from 'react';
import { Shield, Sliders, CheckCircle2 } from 'lucide-react';
import { useAuth } from '../../store/AuthContext';

const STORAGE_PREFIX = 'documind_ws_settings_';

export const SettingsPage: React.FC = () => {
  const { activeWorkspace } = useAuth();
  const storageKey = `${STORAGE_PREFIX}${activeWorkspace?.id || 'default'}`;

  const [topK, setTopK] = useState(5);
  const [hybridWeight, setHybridWeight] = useState(0.5);
  const [enforceCitations, setEnforceCitations] = useState(true);
  const [scanInjections, setScanInjections] = useState(true);
  const [saved, setSaved] = useState(false);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    localStorage.setItem(
      storageKey,
      JSON.stringify({ topK, hybridWeight, enforceCitations, scanInjections })
    );
    setSaved(true);
    window.setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div>
        <h1 className="text-xl font-bold text-warm-text tracking-tight">Workspace Settings</h1>
        <p className="text-xs text-warm-muted mt-0.5">
          Manage search parameters, citation checks, and security defaults for{' '}
          {activeWorkspace?.name || 'your workspace'}
        </p>
      </div>

      <form
        onSubmit={handleSave}
        className="bg-warm-surface border border-warm-border rounded-xl p-6 shadow-sm space-y-6 text-xs"
      >
        <div>
          <h3 className="font-bold text-warm-text text-sm mb-3 border-b border-warm-border pb-2 flex items-center gap-2">
            <Sliders className="w-4 h-4 text-olive" />
            <span>Search &amp; Vector RAG Settings</span>
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label htmlFor="pref-topk" className="block font-medium text-warm-text mb-1">
                Vector Search Top K
              </label>
              <input
                id="pref-topk"
                type="number"
                min={1}
                max={50}
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
                className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md text-warm-text font-mono"
              />
            </div>
            <div>
              <label htmlFor="pref-weight" className="block font-medium text-warm-text mb-1">
                Hybrid Retrieval Weight (0 = Keyword, 1 = Vector)
              </label>
              <input
                id="pref-weight"
                type="number"
                min={0}
                max={1}
                step={0.1}
                value={hybridWeight}
                onChange={(e) => setHybridWeight(Number(e.target.value))}
                className="w-full px-3 py-2 bg-warm-bg border border-warm-border rounded-md text-warm-text font-mono"
              />
            </div>
          </div>
        </div>

        <div>
          <h3 className="font-bold text-warm-text text-sm mb-3 border-b border-warm-border pb-2 flex items-center gap-2">
            <Shield className="w-4 h-4 text-terracotta" />
            <span>Zero-Hallucination &amp; Citation Verification</span>
          </h3>
          <div className="space-y-3">
            <label className="flex items-center gap-2 font-medium text-warm-text cursor-pointer">
              <input
                type="checkbox"
                checked={enforceCitations}
                onChange={(e) => setEnforceCitations(e.target.checked)}
                className="rounded border-warm-border text-olive"
              />
              <span>Enforce citation validation before rendering AI answers</span>
            </label>
            <label className="flex items-center gap-2 font-medium text-warm-text cursor-pointer">
              <input
                type="checkbox"
                checked={scanInjections}
                onChange={(e) => setScanInjections(e.target.checked)}
                className="rounded border-warm-border text-olive"
              />
              <span>Scan uploaded document text for prompt injection attempts</span>
            </label>
          </div>
        </div>

        <div className="pt-2 flex items-center justify-between">
          <div className="text-status-success font-medium flex items-center gap-1.5">
            {saved && (
              <>
                <CheckCircle2 className="w-4 h-4" />
                <span>Preferences saved for this workspace.</span>
              </>
            )}
          </div>
          <button
            type="submit"
            className="px-5 py-2.5 bg-olive text-white rounded-md font-medium text-xs hover:bg-olive-hover"
          >
            Save Preferences
          </button>
        </div>
      </form>
    </div>
  );
};
