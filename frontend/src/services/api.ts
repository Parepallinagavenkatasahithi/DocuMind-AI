const API_BASE = '/api';

export async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {},
  workspaceId?: string
): Promise<T> {
  const token = localStorage.getItem('documind_access_token');
  const activeWorkspace = workspaceId || localStorage.getItem('documind_active_workspace_id');

  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  if (activeWorkspace) {
    headers['X-Workspace-Id'] = activeWorkspace;
  }

  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    });
  } catch (netErr: any) {
    throw new Error('Cannot connect to DocuMind backend API. Please ensure the backend server is running on http://127.0.0.1:8000.');
  }

  if (!response.ok) {
    let errorDetail = `API request failed with status ${response.status}.`;
    try {
      const errData = await response.json();
      errorDetail = errData.detail || errorDetail;
    } catch {
      if (response.status === 500 || response.status === 502 || response.status === 504) {
        errorDetail = `Backend server error (${response.status}). Please ensure FastAPI is running on http://127.0.0.1:8000.`;
      }
    }
    throw new Error(errorDetail);
  }

  return response.json();
}
