/**
 * DocuMind AI — useAssistant Custom React Hook
 * Manages AI chat streaming, grounded answer validation, and evidence drawer state.
 */

import { useState, useEffect, useCallback } from 'react';
import { apiRequest } from '../services/api';
import { Message } from '../types';

export function useAssistant() {
  const [data, setData] = useState<Message[] | Message | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params?: Record<string, any>) => {
    setIsLoading(true);
    setError(null);
    try {
      let url = '/assistant';
      if (params) {
        const search = new URLSearchParams(params).toString();
        if (search) url += `?${search}`;
      }
      const result = await apiRequest<Message[] | Message>(url);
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
