import { authHeaders, clearStoredToken, getStoredToken } from "@/lib/auth";
import { API_BASE_URL } from "@/lib/config";
import { Project, ProjectFormData } from "@/types/project";

export { API_BASE_URL };

export interface HealthResponse {
  status: string;
  ok: boolean;
  latencyMs?: number;
  url: string;
  timestamp: string;
  error?: string;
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

function handleUnauthorized(response: Response): void {
  if (response.status === 401) {
    clearStoredToken();
  }
}

function jsonAuthHeaders(extra?: HeadersInit): HeadersInit {
  return {
    ...authHeaders(),
    ...extra,
  };
}

/**
 * Checks the FastAPI backend health endpoint GET /health
 */
export async function checkBackendHealth(): Promise<HealthResponse> {
  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/health`;
  const startTime = performance.now();

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 4000);

    const response = await fetch(targetUrl, {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
      signal: controller.signal,
      cache: "no-store",
    });

    clearTimeout(timeoutId);
    const latencyMs = Math.round(performance.now() - startTime);

    if (!response.ok) {
      return {
        status: `HTTP ${response.status}`,
        ok: false,
        latencyMs,
        url: targetUrl,
        timestamp: new Date().toISOString(),
        error: `Server responded with status ${response.status}`,
      };
    }

    const data = await response.json();
    return {
      status: data.status || "ok",
      ok: true,
      latencyMs,
      url: targetUrl,
      timestamp: new Date().toISOString(),
    };
  } catch (err: unknown) {
    const latencyMs = Math.round(performance.now() - startTime);
    let errorMessage = "Unable to reach FastAPI server";

    if (err instanceof DOMException && err.name === "AbortError") {
      errorMessage = "Request timed out (server took > 4s to respond)";
    } else if (err instanceof Error) {
      errorMessage = err.message;
    }

    return {
      status: "offline",
      ok: false,
      latencyMs,
      url: targetUrl,
      timestamp: new Date().toISOString(),
      error: errorMessage,
    };
  }
}

/**
 * Retrieves all saved startup projects from the FastAPI backend.
 * GET /projects
 */
export async function fetchProjects(): Promise<Project[]> {
  let queryString = "";
  if (typeof window !== "undefined") {
    const params = new URLSearchParams(window.location.search);
    if (params.get("simulate_offline") === "true") {
      throw new Error("Simulated Backend Unavailability: Connection refused at http://localhost:8000");
    }
    if (params.get("simulate_error") === "true") {
      queryString = "?simulate_error=true";
    }
  }

  if (!getStoredToken()) {
    throw new Error("Not authenticated. Please sign in.");
  }

  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects${queryString}`;
  const response = await fetch(targetUrl, {
    method: "GET",
    headers: authHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    handleUnauthorized(response);
    throw new Error(await readErrorDetail(response, `Failed to fetch projects (HTTP ${response.status})`));
  }

  const data = await response.json();
  return data;
}

/**
 * Retrieves a specific startup project by ID from the FastAPI backend.
 * GET /projects/{id}
 */
export async function fetchProjectById(id: string): Promise<Project> {
  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects/${id}`;
  const response = await fetch(targetUrl, {
    method: "GET",
    headers: authHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    handleUnauthorized(response);
    throw new Error(
      await readErrorDetail(response, `Project not found or server error (HTTP ${response.status})`)
    );
  }

  const data = await response.json();
  return data;
}

/**
 * Creates a new startup project via the FastAPI backend.
 * POST /projects
 */
export async function createProjectApi(formData: ProjectFormData): Promise<Project> {
  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects`;
  const response = await fetch(targetUrl, {
    method: "POST",
    headers: jsonAuthHeaders({
      "Content-Type": "application/json",
    }),
    body: JSON.stringify(formData),
    cache: "no-store",
  });

  if (!response.ok) {
    handleUnauthorized(response);
    throw new Error(await readErrorDetail(response, `Failed to create project (HTTP ${response.status})`));
  }

  const data = await response.json();
  return data;
}

/**
 * Deletes a startup project via the FastAPI backend.
 * DELETE /projects/{id}
 */
export async function deleteProjectApi(id: string): Promise<void> {
  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects/${id}`;
  const response = await fetch(targetUrl, {
    method: "DELETE",
    headers: authHeaders(),
  });

  if (!response.ok) {
    handleUnauthorized(response);
    throw new Error(await readErrorDetail(response, `Failed to delete project (HTTP ${response.status})`));
  }
}

/**
 * Downloads the consolidated venture blueprint as a PDF.
 * GET /projects/{id}/export
 */
export async function exportProjectPdfApi(id: string, projectName?: string): Promise<void> {
  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects/${id}/export`;
  const response = await fetch(targetUrl, {
    method: "GET",
    headers: {
      ...authHeaders(),
      Accept: "application/pdf",
    },
  });

  if (!response.ok) {
    handleUnauthorized(response);
    throw new Error(await readErrorDetail(response, `Failed to export PDF (HTTP ${response.status})`));
  }

  const blob = await response.blob();
  const blobUrl = window.URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = blobUrl;

  const disposition = response.headers.get("content-disposition");
  let filename = `${projectName || id}_Blueprint.pdf`;
  if (disposition && disposition.includes("filename=")) {
    const match = disposition.match(/filename="?([^";]+)"?/);
    if (match && match[1]) {
      filename = match[1];
    }
  }

  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  window.URL.revokeObjectURL(blobUrl);
}

/**
 * Triggers multi-agent pipeline execution.
 * POST /projects/{id}/run
 */
export async function triggerProjectRunApi(id: string): Promise<{ id: string; status: string; message: string }> {
  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects/${id}/run`;
  const response = await fetch(targetUrl, {
    method: "POST",
    headers: authHeaders(),
  });

  if (!response.ok) {
    handleUnauthorized(response);
    throw new Error(await readErrorDetail(response, `Failed to trigger workflow (HTTP ${response.status})`));
  }

  return response.json();
}

/**
 * Polls workflow execution status.
 * GET /projects/{id}/status
 */
export async function fetchProjectStatusApi(id: string): Promise<{
  id: string;
  status: string;
  progress?: number;
  current_agent?: string | null;
  completed_agents?: string[];
  error?: string | null;
  failed_agent?: string | null;
  started_at?: string | null;
  completed_at?: string | null;
}> {
  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects/${id}/status`;
  const response = await fetch(targetUrl, {
    method: "GET",
    headers: authHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    handleUnauthorized(response);
    throw new Error(await readErrorDetail(response, `Failed to fetch status (HTTP ${response.status})`));
  }

  return response.json();
}
