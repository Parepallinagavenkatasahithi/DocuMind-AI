/**
 * DocuMind AI — useDocumentViewer Custom React Hook
 * Manages page navigation, zoom level, citation highlighting, and versions.
 */

import { useState, useEffect, useCallback } from 'react';
import { apiRequest } from '../services/api';
import { DocumentChunk } from '../types';

export function useDocumentViewer() {
  const [data, setData] = useState<DocumentChunk[] | DocumentChunk | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params?: Record<string, any>) => {
    setIsLoading(true);
    setError(null);
    try {
      let url = '/documents/chunks';
      if (params) {
        const search = new URLSearchParams(params).toString();
        if (search) url += `?${search}`;
      }
      const result = await apiRequest<DocumentChunk[] | DocumentChunk>(url);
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
