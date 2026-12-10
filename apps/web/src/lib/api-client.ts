const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  if (!res.ok) {
    throw new Error(`API error ${res.status}: ${await res.text()}`);
  }
  return res.json() as Promise<T>;
}

export interface Target {
  id: string;
  type: string;
  value: string;
  verification_status: string;
  verification_method?: string | null;
}

export interface Finding {
  id: string;
  target_id: string;
  scan_id: string;
  type: string;
  title: string;
  severity: string;
  status: string;
  validated: boolean;
}
