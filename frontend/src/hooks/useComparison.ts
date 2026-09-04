/**
 * DocuMind AI — useComparison Custom React Hook
 * Executes side-by-side document comparison and clause diffing.
 */

import { useState, useEffect, useCallback } from 'react';
import { apiRequest } from '../services/api';
import { CompareResponse } from '../types';

export function useComparison() {
  const [data, setData] = useState<CompareResponse[] | CompareResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params?: Record<string, any>) => {
    setIsLoading(true);
    setError(null);
    try {
      let url = '/intelligence/compare';
      if (params) {
        const search = new URLSearchParams(params).toString();
        if (search) url += `?${search}`;
      }
      const result = await apiRequest<CompareResponse[] | CompareResponse>(url);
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
