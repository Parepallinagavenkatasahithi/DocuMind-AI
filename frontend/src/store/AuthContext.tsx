import React, { createContext, useContext, useEffect, useState } from 'react';
import { User, Workspace } from '../types';
import { apiRequest } from '../services/api';

interface AuthContextType {
  user: User | null;
  workspaces: Workspace[];
  activeWorkspace: Workspace | null;
  isLoading: boolean;
  authError: string | null;
  login: (token: string, refresh: string) => Promise<void>;
  registerUser: (data: Record<string, unknown>) => Promise<void>;
  logout: () => Promise<void>;
  setActiveWorkspace: (ws: Workspace) => void;
  refreshUserData: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [activeWorkspace, setActiveWorkspaceState] = useState<Workspace | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [authError, setAuthError] = useState<string | null>(null);

  const clearTokens = () => {
    localStorage.removeItem('documind_access_token');
    localStorage.removeItem('documind_refresh_token');
    localStorage.removeItem('documind_active_workspace_id');
    setUser(null);
    setWorkspaces([]);
    setActiveWorkspaceState(null);
  };

  const refreshUserData = async () => {
    const token = localStorage.getItem('documind_access_token');
    if (!token) {
      setUser(null);
      setWorkspaces([]);
      setActiveWorkspaceState(null);
      setIsLoading(false);
      return;
    }

    setAuthError(null);
    try {
      const userData = await apiRequest<User>('/auth/me');
      setUser(userData);
      const userWorkspaces = await apiRequest<Workspace[]>('/workspaces');
      setWorkspaces(userWorkspaces);

      const savedWsId = localStorage.getItem('documind_active_workspace_id');
      const matched = savedWsId ? userWorkspaces.find((w) => w.id === savedWsId) : undefined;
      const nextWs = matched || userWorkspaces[0] || null;
      setActiveWorkspaceState(nextWs);
      if (nextWs) {
        localStorage.setItem('documind_active_workspace_id', nextWs.id);
      }
    } catch (err) {
      const status = (err as { status?: number })?.status;
      if (status === 401 || status === 403) {
        clearTokens();
      } else {
        setAuthError(err instanceof Error ? err.message : 'Unable to reach DocuMind API.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    refreshUserData();
  }, []);

  const login = async (accessToken: string, refreshToken: string) => {
    localStorage.setItem('documind_access_token', accessToken);
    localStorage.setItem('documind_refresh_token', refreshToken);
    setIsLoading(true);
    await refreshUserData();
  };

  const registerUser = async (data: Record<string, unknown>) => {
    await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  };

  const logout = async () => {
    try {
      if (localStorage.getItem('documind_access_token')) {
        await apiRequest('/auth/logout', { method: 'POST' });
      }
    } catch {
      // Clear client state even if server logout fails
    } finally {
      clearTokens();
    }
  };

  const setActiveWorkspace = (ws: Workspace) => {
    setActiveWorkspaceState(ws);
    localStorage.setItem('documind_active_workspace_id', ws.id);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        workspaces,
        activeWorkspace,
        isLoading,
        authError,
        login,
        registerUser,
        logout,
        setActiveWorkspace,
        refreshUserData,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within an AuthProvider');
  return context;
};
