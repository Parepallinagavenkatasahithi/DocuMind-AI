import React from 'react';

export const PageLoader: React.FC = () => (
  <div
    role="status"
    aria-live="polite"
    className="flex items-center justify-center py-16 text-xs text-warm-muted"
  >
    Loading workspace view...
  </div>
);
