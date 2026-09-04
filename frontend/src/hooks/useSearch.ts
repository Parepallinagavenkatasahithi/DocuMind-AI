/**
 * DocuMind AI — useSearch Custom React Hook
 * Executes hybrid retrieval search queries with faceted filters.
 */

import { useState, useEffect, useCallback } from 'react';
import { apiRequest } from '../services/api';
import { SearchResultItem } from '../types';

export function useSearch() {
  const [data, setData] = useState<SearchResultItem[] | SearchResultItem | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params?: Record<string, any>) => {
    setIsLoading(true);
    setError(null);
    try {
      let url = '/search';
      if (params) {
        const search = new URLSearchParams(params).toString();
        if (search) url += `?${search}`;
      }
      const result = await apiRequest<SearchResultItem[] | SearchResultItem>(url);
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
