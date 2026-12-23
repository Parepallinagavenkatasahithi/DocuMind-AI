import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiRequest } from '../services/api';
import { useAuth } from '../store/AuthContext';
import { Collection } from '../types';

export function useCollections() {
  const { activeWorkspace } = useAuth();
  const wsId = activeWorkspace?.id;
  return useQuery({
    queryKey: ['collections', wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiRequest<Collection[]>('/collections', {}, wsId),
  });
}

export function useCreateCollection() {
  const qc = useQueryClient();
  const { activeWorkspace } = useAuth();
  return useMutation({
    mutationFn: (payload: { name: string; description?: string; color_accent?: string }) =>
      apiRequest<Collection>(
        '/collections',
        { method: 'POST', body: JSON.stringify(payload) },
        activeWorkspace?.id
      ),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['collections', activeWorkspace?.id] });
    },
  });
}
