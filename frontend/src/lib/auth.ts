import { API_BASE_URL } from "@/lib/config";
import type {
  AuthTokenResponse,
  AuthUser,
  LoginPayload,
  RegisterPayload,
} from "@/types/auth";

export const AUTH_TOKEN_KEY = "launchpilot_access_token";
export const AUTH_CHANGED_EVENT = "launchpilot-auth-changed";

function apiUrl(path: string): string {
  return `${API_BASE_URL.replace(/\/+$/, "")}${path}`;
}

async function readErrorDetail(response: Response, fallback: string): Promise<string> {
  try {
    const errJson = await response.json();
    if (typeof errJson.detail === "string") {
      return errJson.detail;
    }
    if (Array.isArray(errJson.detail)) {
      return errJson.detail
        .map((item: { msg?: string } | string) =>
          typeof item === "string" ? item : item.msg || JSON.stringify(item)
        )
        .join(" ");
    }
    if (errJson.detail) {
      return JSON.stringify(errJson.detail);
    }
  } catch {
    // ignore JSON parse failure
  }
  return fallback;
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }
  try {
    return localStorage.getItem(AUTH_TOKEN_KEY);
  } catch {
    return null;
  }
}

export function storeToken(token: string): void {
  if (typeof window === "undefined") {
    return;
  }
  localStorage.setItem(AUTH_TOKEN_KEY, token);
  window.dispatchEvent(new Event(AUTH_CHANGED_EVENT));
}

export function clearStoredToken(): void {
  if (typeof window === "undefined") {
    return;
  }
  try {
    localStorage.removeItem(AUTH_TOKEN_KEY);
  } catch {
    // ignore storage failures
  }
  window.dispatchEvent(new Event(AUTH_CHANGED_EVENT));
}

export function authHeaders(token?: string | null): HeadersInit {
  const resolved = token === undefined ? getStoredToken() : token;
  if (!resolved) {
    return {
      Accept: "application/json",
    };
  }
  return {
    Accept: "application/json",
    Authorization: `Bearer ${resolved}`,
  };
}

export async function registerUser(payload: RegisterPayload): Promise<AuthTokenResponse> {
  const response = await fetch(apiUrl("/auth/register"), {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(
      await readErrorDetail(response, `Registration failed (HTTP ${response.status})`)
    );
  }

  return response.json();
}

export async function loginUser(payload: LoginPayload): Promise<AuthTokenResponse> {
  const response = await fetch(apiUrl("/auth/login"), {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(
      await readErrorDetail(response, `Sign in failed (HTTP ${response.status})`)
    );
  }

  return response.json();
}

export async function fetchCurrentUser(token?: string | null): Promise<AuthUser> {
  const response = await fetch(apiUrl("/auth/me"), {
    method: "GET",
    headers: authHeaders(token),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(
      await readErrorDetail(response, `Failed to load session (HTTP ${response.status})`)
    );
  }

  return response.json();
}

export async function logoutUser(token?: string | null): Promise<void> {
  const resolved = token === undefined ? getStoredToken() : token;
  if (!resolved) {
    return;
  }

  try {
    await fetch(apiUrl("/auth/logout"), {
      method: "POST",
      headers: authHeaders(resolved),
      cache: "no-store",
    });
  } catch {
    // Local logout should succeed even if the network call fails.
  }
}
