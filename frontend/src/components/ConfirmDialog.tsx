import React, { useEffect } from 'react';
import { X } from 'lucide-react';

interface ConfirmDialogProps {
  open: boolean;
  title: string;
  description: string;
  confirmLabel?: string;
  destructive?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

export const ConfirmDialog: React.FC<ConfirmDialogProps> = ({
  open,
  title,
  description,
  confirmLabel = 'Confirm',
  destructive = false,
  onConfirm,
  onCancel,
}) => {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onCancel();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onCancel]);

  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="confirm-dialog-title"
      className="fixed inset-0 z-50 bg-warm-text/40 flex items-center justify-center p-4"
    >
      <div className="w-full max-w-sm bg-warm-surface border border-warm-border rounded-xl p-5 shadow-lg space-y-4">
        <div className="flex justify-between items-start gap-2">
          <h3 id="confirm-dialog-title" className="text-sm font-bold text-warm-text">
            {title}
          </h3>
          <button
            type="button"
            onClick={onCancel}
            aria-label="Close dialog"
            className="text-warm-muted hover:text-warm-text"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
        <p className="text-xs text-warm-muted leading-relaxed">{description}</p>
        <div className="flex justify-end gap-2 pt-1">
          <button
            type="button"
            onClick={onCancel}
            className="px-3.5 py-1.5 bg-warm-bg border border-warm-border rounded-md text-xs font-medium text-warm-text"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={onConfirm}
            className={`px-3.5 py-1.5 rounded-md text-xs font-medium text-white ${
              destructive ? 'bg-status-danger hover:opacity-90' : 'bg-olive hover:bg-olive-hover'
            }`}
          >
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
};
