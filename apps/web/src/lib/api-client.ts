export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
export const LANDING_URL = process.env.NEXT_PUBLIC_LANDING_URL || "http://localhost:3000";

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
  created_at: string;
}

export interface ScanRecord {
  id: string;
  target_id: string;
  kind: string;
  mode: string;
  status: string;
  started_at: string;
  finished_at?: string | null;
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
  fingerprint: string;
  data: {
    description?: string;
    source_tool?: string;
    location?: { host?: string; port?: number; url?: string; file_path?: string; line_start?: number };
    remediation?: { summary?: string };
  };
}

export interface ScoreReport {
  target_id: string;
  score: number;
  quantum_risk: number;
  grade: string;
  total_assets: number;
  vulnerable_assets: number;
  safe_assets: number;
  contributors: Array<{
    asset_name: string;
    algorithm: string;
    quantum_status: string;
    location: string;
    weight: number;
    reason: string;
  }>;
}
