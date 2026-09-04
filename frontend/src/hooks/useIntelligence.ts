/**
 * DocuMind AI — useIntelligence Custom React Hook
 * Executes summarization, schema extraction, and classification.
 */

import { useState, useEffect, useCallback } from 'react';
import { apiRequest } from '../services/api';
import { SummarizeResponse } from '../types';

export function useIntelligence() {
  const [data, setData] = useState<SummarizeResponse[] | SummarizeResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params?: Record<string, any>) => {
    setIsLoading(true);
    setError(null);
    try {
      let url = '/intelligence';
      if (params) {
        const search = new URLSearchParams(params).toString();
        if (search) url += `?${search}`;
      }
      const result = await apiRequest<SummarizeResponse[] | SummarizeResponse>(url);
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
