const API_BASE = '/api';

let refreshPromise: Promise<string | null> | null = null;

async function tryRefreshAccessToken(): Promise<string | null> {
  const refreshToken = localStorage.getItem('documind_refresh_token');
  if (!refreshToken) return null;

  if (!refreshPromise) {
    refreshPromise = (async () => {
      try {
        const res = await fetch(`${API_BASE}/auth/refresh`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh_token: refreshToken }),
        });
        if (!res.ok) return null;
        const data = await res.json();
        if (data.access_token) {
          localStorage.setItem('documind_access_token', data.access_token);
          if (data.refresh_token) {
            localStorage.setItem('documind_refresh_token', data.refresh_token);
          }
          return data.access_token as string;
        }
        return null;
      } catch {
        return null;
      } finally {
        refreshPromise = null;
      }
    })();
  }
  return refreshPromise;
}

function buildHeaders(options: RequestInit, workspaceId?: string, tokenOverride?: string | null): Record<string, string> {
  const token = tokenOverride ?? localStorage.getItem('documind_access_token');
  const activeWorkspace = workspaceId || localStorage.getItem('documind_active_workspace_id');
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  if (token) headers['Authorization'] = `Bearer ${token}`;
  if (activeWorkspace) headers['X-Workspace-Id'] = activeWorkspace;
  if (options.body && !(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  return headers;
}

export async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {},
  workspaceId?: string
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers: buildHeaders(options, workspaceId),
    });
  } catch {
    throw new Error('Cannot connect to DocuMind backend API. Please ensure the backend server is running on http://127.0.0.1:8000.');
  }

  if (response.status === 401 && !endpoint.startsWith('/auth/')) {
    const newToken = await tryRefreshAccessToken();
    if (newToken) {
      response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers: buildHeaders(options, workspaceId, newToken),
      });
    }
  }

  if (!response.ok) {
    let errorDetail = `API request failed with status ${response.status}.`;
    try {
      const errData = await response.json();
      errorDetail = errData.detail || errorDetail;
    } catch {
      if (response.status >= 500) {
        errorDetail = `Backend server error (${response.status}). Please ensure FastAPI is running on http://127.0.0.1:8000.`;
      }
    }
    const err = new Error(errorDetail) as Error & { status?: number };
    err.status = response.status;
    throw err;
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}

export async function apiDownloadBlob(endpoint: string, filename: string, workspaceId?: string): Promise<void> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    method: 'GET',
    headers: buildHeaders({}, workspaceId),
  });
  if (!response.ok) {
    throw new Error(`Download failed with status ${response.status}.`);
  }
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}
