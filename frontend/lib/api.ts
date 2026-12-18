const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8088";

export class ApiError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export async function apiFetch<T>(
  path: string,
  token: string | null,
  options: RequestInit = {}
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    cache: "no-store",
  });
  if (!res.ok) {
    let code = `HTTP_${res.status}`;
    let msg = res.statusText || "Request failed";
    try {
      const body = await res.json();
      if (body?.detail?.error_code) code = body.detail.error_code;
      if (body?.detail?.message) msg = body.detail.message;
    } catch {
      // ignore non-JSON error body
    }
    throw new ApiError(res.status, code, msg);
  }
  return res.json() as Promise<T>;
}

export interface AuthMeResponse {
  user_id: string;
  role: string;
  authorized_databases: string[];
}

export interface DatabaseInfo {
  database_id: string;
  engine: string;
}

export interface ProtectedQueryResponse {
  request_id: string;
  role: string;
  database_id: string;
  status: string;
  columns: string[];
  rows: Record<string, unknown>[];
  rows_returned: number;
  total_protected_cells: number;
  masking_action_counts: Record<string, number>;
  policy_version: string;
  catalog_version: string;
  elapsed_seconds: number;
  error_code?: string | null;
  error_reason?: string | null;
}
