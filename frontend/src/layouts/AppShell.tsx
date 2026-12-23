import React, { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  FileText,
  FolderKanban,
  Sparkles,
  Search,
  BarChart3,
  FileBarChart,
  Settings as SettingsIcon,
  Users,
  HardDrive,
  LogOut,
  ChevronDown,
  Layers,
  GitCompare,
  Menu,
  X,
} from 'lucide-react';
import { useAuth } from '../store/AuthContext';
import { TopHeader } from './TopHeader';

const NAV_ITEMS = [
  { to: '/app', label: 'Workspace', icon: Layers, end: true },
  { to: '/app/documents', label: 'Documents', icon: FileText },
  { to: '/app/collections', label: 'Collections', icon: FolderKanban },
  { to: '/app/assistant', label: 'AI Assistant', icon: Sparkles, accent: true },
  { to: '/app/compare', label: 'Compare Docs', icon: GitCompare },
  { to: '/app/search', label: 'Hybrid Search', icon: Search },
  { to: '/app/reports', label: 'Reports', icon: FileBarChart },
  { to: '/app/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/app/users', label: 'Users & Roles', icon: Users },
  { to: '/app/settings', label: 'Settings', icon: SettingsIcon },
];

export const AppShell: React.FC = () => {
  const { user, workspaces, activeWorkspace, setActiveWorkspace, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <div className="flex h-screen bg-warm-bg text-warm-text overflow-hidden">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:px-3 focus:py-2 focus:bg-olive focus:text-white focus:rounded-md text-xs"
      >
        Skip to main content
      </a>

      <button
        type="button"
        aria-label={mobileOpen ? 'Close navigation menu' : 'Open navigation menu'}
        onClick={() => setMobileOpen((prev) => !prev)}
        className="md:hidden fixed bottom-4 right-4 z-40 p-3 rounded-full bg-olive text-white shadow-md"
      >
        {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
      </button>

      <aside
        className={`${
          mobileOpen ? 'fixed inset-y-0 left-0 z-30 flex' : 'hidden md:flex'
        } w-64 bg-warm-surface border-r border-warm-border flex-col justify-between flex-shrink-0`}
      >
        <div>
          <div className="p-4 border-b border-warm-border flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-olive text-white flex items-center justify-center font-bold text-sm shadow-sm">
              <FileText className="w-4 h-4" aria-hidden="true" />
            </div>
            <div>
              <h1 className="font-semibold text-sm text-warm-text leading-none tracking-tight">
                DocuMind AI
              </h1>
              <span className="text-[10px] text-warm-muted uppercase tracking-wider font-medium">
                Enterprise Intelligence
              </span>
            </div>
          </div>

          <div className="p-3 border-b border-warm-border">
            <label htmlFor="workspace-switcher" className="sr-only">
              Active Workspace
            </label>
            <div className="relative">
              <select
                id="workspace-switcher"
                value={activeWorkspace?.id || ''}
                onChange={(e) => {
                  const ws = workspaces.find((w) => w.id === e.target.value);
                  if (ws) setActiveWorkspace(ws);
                }}
                className="w-full appearance-none bg-warm-bg border border-warm-border text-warm-text text-xs rounded-md pl-3 pr-8 py-2 font-medium focus:outline-none focus:border-olive cursor-pointer"
              >
                {workspaces.map((ws) => (
                  <option key={ws.id} value={ws.id}>
                    {ws.name}
                  </option>
                ))}
              </select>
              <ChevronDown
                className="w-3.5 h-3.5 text-warm-muted absolute right-2.5 top-2.5 pointer-events-none"
                aria-hidden="true"
              />
            </div>
          </div>

          <nav aria-label="Main navigation" className="p-3 space-y-1 text-xs">
            {NAV_ITEMS.map(({ to, label, icon: Icon, end, accent }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                    isActive
                      ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive'
                      : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                  }`
                }
              >
                <Icon
                  className={`w-4 h-4 ${accent ? 'text-terracotta' : ''}`}
                  aria-hidden="true"
                />
                <span>{label}</span>
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="p-3 border-t border-warm-border space-y-3">
          <div className="bg-warm-bg p-2.5 rounded-md border border-warm-border text-xs">
            <div className="flex justify-between items-center text-warm-muted font-medium">
              <span className="flex items-center gap-1.5">
                <HardDrive className="w-3.5 h-3.5" aria-hidden="true" /> Active Workspace
              </span>
              <span className="truncate max-w-[90px]">{activeWorkspace?.name || '—'}</span>
            </div>
          </div>

          <div className="flex items-center justify-between pt-1">
            <div className="flex items-center gap-2 overflow-hidden">
              <div className="w-7 h-7 rounded-full bg-olive-light text-olive font-bold text-xs flex items-center justify-center flex-shrink-0">
                {user?.full_name?.charAt(0) || 'U'}
              </div>
              <div className="truncate text-xs">
                <p className="font-medium text-warm-text truncate leading-tight">
                  {user?.full_name}
                </p>
                <p className="text-[10px] text-warm-muted uppercase font-semibold leading-tight">
                  {user?.system_role || 'MEMBER'}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              title="Logout"
              aria-label="Log out"
              className="p-1.5 text-warm-muted hover:text-status-danger hover:bg-warm-bg rounded transition-colors"
            >
              <LogOut className="w-4 h-4" aria-hidden="true" />
            </button>
          </div>
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <TopHeader />
        <main id="main-content" className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
