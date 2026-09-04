import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  FileText,
  FolderKanban,
  Sparkles,
  Search,
  UploadCloud,
  BarChart3,
  FileBarChart,
  Settings as SettingsIcon,
  Users,
  HardDrive,
  LogOut,
  ChevronDown,
  Layers,
  History,
  GitCompare,
} from 'lucide-react';
import { useAuth } from '../store/AuthContext';
import { TopHeader } from './TopHeader';

export const AppShell: React.FC = () => {
  const { user, workspaces, activeWorkspace, setActiveWorkspace, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="flex h-screen bg-warm-bg text-warm-text overflow-hidden">
      {/* LEFT SIDEBAR */}
      <aside className="w-64 bg-warm-surface border-r border-warm-border flex flex-col justify-between flex-shrink-0">
        <div>
          {/* Brand Logo & Header */}
          <div className="p-4 border-b border-warm-border flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-olive text-white flex items-center justify-center font-bold text-sm shadow-sm">
              <FileText className="w-4 h-4" />
            </div>
            <div>
              <h1 className="font-semibold text-sm text-warm-text leading-none tracking-tight">DocuMind AI</h1>
              <span className="text-[10px] text-warm-muted uppercase tracking-wider font-medium">Enterprise Intelligence</span>
            </div>
          </div>

          {/* Workspace Selector */}
          <div className="p-3 border-b border-warm-border">
            <div className="relative">
              <select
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
              <ChevronDown className="w-3.5 h-3.5 text-warm-muted absolute right-2.5 top-2.5 pointer-events-none" />
            </div>
          </div>

          {/* Primary Navigation */}
          <nav className="p-3 space-y-1 text-xs">
            <NavLink
              to="/app"
              end
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <Layers className="w-4 h-4" />
              <span>Workspace</span>
            </NavLink>

            <NavLink
              to="/app/documents"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <FileText className="w-4 h-4" />
              <span>Documents</span>
            </NavLink>

            <NavLink
              to="/app/collections"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <FolderKanban className="w-4 h-4" />
              <span>Collections</span>
            </NavLink>

            <NavLink
              to="/app/assistant"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <Sparkles className="w-4 h-4 text-terracotta" />
              <span>AI Assistant</span>
            </NavLink>

            <NavLink
              to="/app/compare"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <GitCompare className="w-4 h-4" />
              <span>Compare Docs</span>
            </NavLink>

            <div className="py-2">
              <div className="h-px bg-warm-border"></div>
            </div>

            <NavLink
              to="/app/search"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <Search className="w-4 h-4" />
              <span>Hybrid Search</span>
            </NavLink>

            <NavLink
              to="/app/reports"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <FileBarChart className="w-4 h-4" />
              <span>Reports</span>
            </NavLink>

            <NavLink
              to="/app/analytics"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <BarChart3 className="w-4 h-4" />
              <span>Analytics</span>
            </NavLink>

            <div className="py-2">
              <div className="h-px bg-warm-border"></div>
            </div>

            <NavLink
              to="/app/users"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <Users className="w-4 h-4" />
              <span>Users & Roles</span>
            </NavLink>

            <NavLink
              to="/app/settings"
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-md font-medium transition-colors ${
                  isActive ? 'bg-warm-bg text-olive font-semibold border-l-2 border-olive' : 'text-warm-muted hover:text-warm-text hover:bg-warm-bg'
                }`
              }
            >
              <SettingsIcon className="w-4 h-4" />
              <span>Settings</span>
            </NavLink>
          </nav>
        </div>

        {/* Sidebar Footer: Storage & User Menu */}
        <div className="p-3 border-t border-warm-border space-y-3">
          {/* Storage Usage Bar */}
          <div className="bg-warm-bg p-2.5 rounded-md border border-warm-border text-xs">
            <div className="flex justify-between items-center text-warm-muted mb-1 font-medium">
              <span className="flex items-center gap-1.5"><HardDrive className="w-3.5 h-3.5" /> Storage</span>
              <span>18.4 MB / 1 GB</span>
            </div>
            <div className="w-full bg-warm-border h-1.5 rounded-full overflow-hidden">
              <div className="bg-olive h-full w-[18%]"></div>
            </div>
          </div>

          {/* Account Profile Footer */}
          <div className="flex items-center justify-between pt-1">
            <div className="flex items-center gap-2 overflow-hidden">
              <div className="w-7 h-7 rounded-full bg-olive-light text-olive font-bold text-xs flex items-center justify-center flex-shrink-0">
                {user?.full_name?.charAt(0) || 'U'}
              </div>
              <div className="truncate text-xs">
                <p className="font-medium text-warm-text truncate leading-tight">{user?.full_name}</p>
                <p className="text-[10px] text-warm-muted uppercase font-semibold leading-tight">OWNER</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              title="Logout"
              className="p-1.5 text-warm-muted hover:text-status-danger hover:bg-warm-bg rounded transition-colors"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT AREA */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <TopHeader />
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
