/**
 * DocuMind AI — useWorkspaceMembers Custom React Hook
 * Manages workspace team members and role assignments.
 */

import { useState, useEffect, useCallback } from 'react';
import { apiRequest } from '../services/api';
import { WorkspaceMember } from '../types';

export function useWorkspaceMembers() {
  const [data, setData] = useState<WorkspaceMember[] | WorkspaceMember | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params?: Record<string, any>) => {
    setIsLoading(true);
    setError(null);
    try {
      let url = '/workspaces/members';
      if (params) {
        const search = new URLSearchParams(params).toString();
        if (search) url += `?${search}`;
      }
      const result = await apiRequest<WorkspaceMember[] | WorkspaceMember>(url);
      setData(result);
    } catch (err: any) {
      setError(err.message || 'An error occurred while fetching data.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return { data, isLoading, error, refetch: fetchData };
}
