const TOKEN_KEY = "trilha_token";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

import type {
  Certification,
  CertificationPerformance,
  GeneratedSession,
  Provider,
  Topic,
} from "../types";

interface UserCertification {
  user_id: number;
  certification_id: number;
  selected_at: string;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`/api/v1${path}`, { ...options, headers });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Erro ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const api = {
  register: (email: string, name: string, password: string) =>
    request<{ access_token: string }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, name, password }),
    }),

  login: (email: string, password: string) =>
    request<{ access_token: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  listProviders: () => request<Provider[]>("/providers"),

  listCertifications: (providerId: number) =>
    request<Certification[]>(`/providers/${providerId}/certifications`),

  listTopics: (certificationId: number) => request<Topic[]>(`/certifications/${certificationId}/topics`),

  selectCertification: (certificationId: number) =>
    request<UserCertification>(`/certifications/${certificationId}/select`, { method: "POST" }),

  myCertifications: () => request<UserCertification[]>("/certifications/me"),

  generateSession: (certificationId: number, size = 20) =>
    request<GeneratedSession>("/sessions/generate", {
      method: "POST",
      body: JSON.stringify({ certification_id: certificationId, size }),
    }),

  submitAnswer: (questionId: number, selectedOptionId: number) =>
    request<import("../types").AnswerResult>("/questions/answer", {
      method: "POST",
      body: JSON.stringify({ question_id: questionId, selected_option_id: selectedOptionId }),
    }),

  getPerformance: (certificationId: number) =>
    request<CertificationPerformance>(`/performance/${certificationId}`),
};
