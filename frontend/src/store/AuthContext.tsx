import React, { createContext, useContext, useEffect, useState } from 'react';
import { User, Workspace } from '../types';
import { apiRequest } from '../services/api';

interface AuthContextType {
  user: User | null;
  workspaces: Workspace[];
  activeWorkspace: Workspace | null;
  isLoading: boolean;
  login: (token: string, refresh: string) => Promise<void>;
  registerUser: (data: any) => Promise<void>;
  logout: () => void;
  setActiveWorkspace: (ws: Workspace) => void;
  refreshUserData: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [activeWorkspace, setActiveWorkspaceState] = useState<Workspace | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const refreshUserData = async () => {
    const token = localStorage.getItem('documind_access_token');
    if (!token) {
      setUser(null);
      setWorkspaces([]);
      setActiveWorkspaceState(null);
      setIsLoading(false);
      return;
    }

    try {
      const userData = await apiRequest<User>('/auth/me');
      setUser(userData);

      const userWorkspaces = await apiRequest<Workspace[]>('/workspaces');
      setWorkspaces(userWorkspaces);

      const savedWsId = localStorage.getItem('documind_active_workspace_id');
      if (savedWsId) {
        const found = userWorkspaces.find((w) => w.id === savedWsId);
        if (found) {
          setActiveWorkspaceState(found);
        } else if (userWorkspaces.length > 0) {
          setActiveWorkspaceState(userWorkspaces[0]);
          localStorage.setItem('documind_active_workspace_id', userWorkspaces[0].id);
        }
      } else if (userWorkspaces.length > 0) {
        setActiveWorkspaceState(userWorkspaces[0]);
        localStorage.setItem('documind_active_workspace_id', userWorkspaces[0].id);
      }
    } catch (err) {
      console.error('Failed restoring auth state:', err);
      localStorage.removeItem('documind_access_token');
      localStorage.removeItem('documind_refresh_token');
      setUser(null);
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

  const registerUser = async (data: any) => {
    await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  };

  const logout = () => {
    localStorage.removeItem('documind_access_token');
    localStorage.removeItem('documind_refresh_token');
    localStorage.removeItem('documind_active_workspace_id');
    setUser(null);
    setWorkspaces([]);
    setActiveWorkspaceState(null);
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
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
