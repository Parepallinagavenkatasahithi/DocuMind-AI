import { useQuery } from '@tanstack/react-query';
import { apiRequest } from '../services/api';
import { useAuth } from '../store/AuthContext';
import { DashboardAnalytics } from '../types';

export function useAnalytics() {
  const { activeWorkspace } = useAuth();
  const wsId = activeWorkspace?.id;
  return useQuery({
    queryKey: ['analytics', wsId],
    enabled: Boolean(wsId),
    queryFn: () => apiRequest<DashboardAnalytics>('/analytics/dashboard', {}, wsId),
  });
}
