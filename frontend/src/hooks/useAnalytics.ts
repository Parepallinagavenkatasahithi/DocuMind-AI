/**
 * DocuMind AI — useAnalytics Custom React Hook
 * Fetches database metrics, storage breakdown, and query performance.
 */

import { useState, useEffect, useCallback } from 'react';
import { apiRequest } from '../services/api';
import { DashboardAnalytics } from '../types';

export function useAnalytics() {
  const [data, setData] = useState<DashboardAnalytics[] | DashboardAnalytics | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params?: Record<string, any>) => {
    setIsLoading(true);
    setError(null);
    try {
      let url = '/analytics';
      if (params) {
        const search = new URLSearchParams(params).toString();
        if (search) url += `?${search}`;
      }
      const result = await apiRequest<DashboardAnalytics[] | DashboardAnalytics>(url);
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
