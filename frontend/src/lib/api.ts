import { Project, ProjectFormData } from "@/types/project";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface HealthResponse {
  status: string;
  ok: boolean;
  latencyMs?: number;
  url: string;
  timestamp: string;
  error?: string;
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

  const targetUrl = `${API_BASE_URL.replace(/\/+$/, "")}/projects${queryString}`;
  const response = await fetch(targetUrl, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    let errorDetail = `Failed to fetch projects (HTTP ${response.status})`;
    try {
      const errJson = await response.json();
      if (errJson.detail) {
        errorDetail = typeof errJson.detail === "string" ? errJson.detail : JSON.stringify(errJson.detail);
      }
    } catch {
      // ignore JSON parse failure
    }
    throw new Error(errorDetail);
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
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Project not found or server error (HTTP ${response.status})`);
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
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(formData),
    cache: "no-store",
  });

  if (!response.ok) {
    let errorDetail = `Failed to create project (HTTP ${response.status})`;
    try {
      const errJson = await response.json();
      if (errJson.detail) {
        errorDetail = typeof errJson.detail === "string" ? errJson.detail : JSON.stringify(errJson.detail);
      }
    } catch {
      // ignore parse failure
    }
    throw new Error(errorDetail);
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
    headers: {
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(`Failed to delete project (HTTP ${response.status})`);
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
      Accept: "application/pdf",
    },
  });

  if (!response.ok) {
    let errorDetail = `Failed to export PDF (HTTP ${response.status})`;
    try {
      const errJson = await response.json();
      if (errJson.detail) {
        errorDetail = typeof errJson.detail === "string" ? errJson.detail : JSON.stringify(errJson.detail);
      }
    } catch {
      // ignore JSON parse failure
    }
    throw new Error(errorDetail);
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
    headers: {
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    let errorDetail = `Failed to trigger workflow (HTTP ${response.status})`;
    try {
      const errJson = await response.json();
      if (errJson.detail) {
        errorDetail = typeof errJson.detail === "string" ? errJson.detail : JSON.stringify(errJson.detail);
      }
    } catch {
      // ignore
    }
    throw new Error(errorDetail);
  }

  return response.json();
}

