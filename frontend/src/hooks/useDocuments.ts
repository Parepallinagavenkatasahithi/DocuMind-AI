import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiRequest } from '../services/api';
import { useAuth } from '../store/AuthContext';
import { DocumentCategory, DocumentItem } from '../types';

export function useDocuments(category?: DocumentCategory | 'ALL') {
  const { activeWorkspace } = useAuth();
  const wsId = activeWorkspace?.id;
  return useQuery({
    queryKey: ['documents', wsId, category || 'ALL'],
    enabled: Boolean(wsId),
    queryFn: () => {
      const qs = category && category !== 'ALL' ? `?category=${category}` : '';
      return apiRequest<DocumentItem[]>(`/documents${qs}`, {}, wsId);
    },
  });
}

export function useDeleteDocument() {
  const qc = useQueryClient();
  const { activeWorkspace } = useAuth();
  return useMutation({
    mutationFn: (docId: string) =>
      apiRequest(`/documents/${docId}`, { method: 'DELETE' }, activeWorkspace?.id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['documents', activeWorkspace?.id] });
      qc.invalidateQueries({ queryKey: ['analytics', activeWorkspace?.id] });
    },
  });
}
