import { MainlineDecisionDetailResponse, MainlineDecisionResponse } from "@/lib/types";

const INTERNAL_API_BASE_URL = process.env.INTERNAL_API_BASE_URL || "http://127.0.0.1:8000/api";
const PUBLIC_API_BASE_PATH = process.env.NEXT_PUBLIC_API_BASE_PATH || "/api";

function getApiBaseUrl(): string {
  return typeof window === "undefined" ? INTERNAL_API_BASE_URL : PUBLIC_API_BASE_PATH;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${getApiBaseUrl()}${path}`, { cache: "no-store", ...init });
  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }
  return response.json();
}

export async function getMainlineDecisions(): Promise<MainlineDecisionResponse> {
  return request<MainlineDecisionResponse>("/mainline-decisions");
}

export async function getMainlineDecisionDetail(themeId: number): Promise<MainlineDecisionDetailResponse> {
  return request<MainlineDecisionDetailResponse>(`/mainline-decisions/${themeId}`);
}
