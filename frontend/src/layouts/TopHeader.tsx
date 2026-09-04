import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Bell, User as UserIcon, Command, Sparkles } from 'lucide-react';
import { useAuth } from '../store/AuthContext';

export const TopHeader: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/app/search?q=${encodeURIComponent(searchQuery)}`);
    }
  };

  return (
    <header className="h-16 bg-warm-surface border-b border-warm-border px-6 flex items-center justify-between sticky top-0 z-10">
      {/* Global Document Search */}
      <form onSubmit={handleSearchSubmit} className="flex-1 max-w-xl">
        <div className="relative flex items-center">
          <Search className="absolute left-3 w-4 h-4 text-warm-muted" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search documents, collections or ask DocuMind..."
            className="w-full pl-9 pr-12 py-2 text-sm bg-warm-bg border border-warm-border rounded-md focus:outline-none focus:border-olive transition-colors text-warm-text placeholder:text-warm-muted"
          />
          <div className="absolute right-3 flex items-center gap-1 text-[11px] font-medium text-warm-muted bg-warm-surface px-1.5 py-0.5 rounded border border-warm-border">
            <Command className="w-3 h-3" />
            <span>K</span>
          </div>
        </div>
      </form>

      {/* Right Controls */}
      <div className="flex items-center gap-4">
        {/* Quick Ask AI button */}
        <button
          onClick={() => navigate('/app/assistant')}
          className="flex items-center gap-2 px-3 py-1.5 text-xs font-medium bg-olive-light text-olive hover:bg-olive hover:text-white rounded-md transition-colors border border-olive/20"
        >
          <Sparkles className="w-3.5 h-3.5" />
          <span>Ask DocuMind</span>
        </button>

        {/* Notifications */}
        <button className="p-2 text-warm-muted hover:text-warm-text hover:bg-warm-bg rounded-md transition-colors relative">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-terracotta rounded-full"></span>
        </button>

        {/* User Profile Summary */}
        <div className="flex items-center gap-2.5 pl-3 border-l border-warm-border">
          <div className="w-8 h-8 rounded-full bg-warm-bg border border-warm-border flex items-center justify-center text-warm-text font-semibold text-xs">
            {user?.full_name?.charAt(0).toUpperCase() || 'U'}
          </div>
          <div className="hidden sm:block text-left">
            <p className="text-xs font-medium text-warm-text leading-tight">{user?.full_name || 'Enterprise User'}</p>
            <p className="text-[11px] text-warm-muted leading-tight">{user?.email}</p>
          </div>
        </div>
      </div>
    </header>
  );
};
