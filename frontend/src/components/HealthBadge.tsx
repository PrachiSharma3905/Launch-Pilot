"use client";

import React, { useEffect, useState } from "react";
import { checkBackendHealth, HealthResponse, API_BASE_URL } from "@/lib/api";
import { Activity, RefreshCw, CheckCircle2, AlertCircle, ExternalLink } from "lucide-react";

export function HealthBadge({ compact = false }: { compact?: boolean }) {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [showDetails, setShowDetails] = useState<boolean>(false);

  const fetchHealth = async () => {
    setLoading(true);
    try {
      const res = await checkBackendHealth();
      setHealth(res);
    } catch {
      setHealth({
        status: "error",
        ok: false,
        url: `${API_BASE_URL}/health`,
        timestamp: new Date().toISOString(),
        error: "Request failed",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    const runCheck = async () => {
      try {
        const res = await checkBackendHealth();
        if (active) setHealth(res);
      } catch {
        if (active) {
          setHealth({
            status: "error",
            ok: false,
            url: `${API_BASE_URL}/health`,
            timestamp: new Date().toISOString(),
            error: "Request failed",
          });
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    void runCheck();
    // Poll every 30 seconds
    const interval = setInterval(() => {
      void runCheck();
    }, 30000);
    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  const isOk = health?.ok === true;

  if (compact) {
    return (
      <div className="relative inline-block">
        <button
          onClick={() => setShowDetails(!showDetails)}
          className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border transition-colors ${
            loading
              ? "bg-slate-100 dark:bg-slate-800 text-slate-500 border-slate-300 dark:border-slate-700"
              : isOk
              ? "bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400 border-emerald-200 dark:border-emerald-800/80"
              : "bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-400 border-rose-200 dark:border-rose-800/80"
          }`}
          title="Click to view FastAPI health status"
        >
          <span
            className={`w-2 h-2 rounded-full ${
              loading
                ? "bg-slate-400 animate-pulse"
                : isOk
                ? "bg-emerald-500 animate-pulse shadow-[0_0_8px_rgba(16,185,129,0.7)]"
                : "bg-rose-500"
            }`}
          />
          <span>API: {loading ? "Checking..." : isOk ? "Online" : "Offline"}</span>
        </button>

        {showDetails && (
          <div className="absolute right-0 mt-2 w-72 p-3 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-xl z-50 text-xs">
            <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-100 dark:border-slate-800">
              <span className="font-semibold text-slate-900 dark:text-slate-100 flex items-center gap-1.5">
                <Activity className="w-3.5 h-3.5 text-indigo-500" /> Backend Diagnostics
              </span>
              <button
                onClick={fetchHealth}
                disabled={loading}
                className="text-slate-500 hover:text-slate-900 dark:hover:text-slate-100 p-1"
                title="Refresh health check"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
              </button>
            </div>
            <div className="space-y-1.5 text-slate-600 dark:text-slate-400">
              <div className="flex justify-between">
                <span>Status:</span>
                <span className={isOk ? "text-emerald-500 font-medium" : "text-rose-500 font-medium"}>
                  {loading ? "Checking..." : isOk ? "200 OK" : "Unreachable"}
                </span>
              </div>
              <div className="flex justify-between">
                <span>Endpoint:</span>
                <code className="text-[11px] bg-slate-100 dark:bg-slate-800 px-1 py-0.5 rounded text-slate-800 dark:text-slate-200 truncate max-w-[150px]">
                  {health?.url || `${API_BASE_URL}/health`}
                </code>
              </div>
              {health?.latencyMs !== undefined && (
                <div className="flex justify-between">
                  <span>Latency:</span>
                  <span className="font-mono text-slate-700 dark:text-slate-300">{health.latencyMs} ms</span>
                </div>
              )}
              {health?.error && (
                <div className="mt-2 p-2 rounded bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 text-[11px] leading-tight border border-rose-200/60 dark:border-rose-900/60">
                  {health.error}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="flex items-center gap-2 p-2 px-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-white/70 dark:bg-slate-900/70 backdrop-blur-sm text-xs">
      <div className="flex items-center gap-2">
        <span
          className={`w-2.5 h-2.5 rounded-full ${
            loading
              ? "bg-slate-400 animate-pulse"
              : isOk
              ? "bg-emerald-500 animate-pulse shadow-[0_0_8px_rgba(16,185,129,0.7)]"
              : "bg-rose-500 shadow-[0_0_8px_rgba(239,68,68,0.7)]"
          }`}
        />
        <div className="flex flex-col">
          <div className="flex items-center gap-1.5 font-medium text-slate-900 dark:text-slate-100">
            {loading ? (
              <span>Checking FastAPI...</span>
            ) : isOk ? (
              <span className="flex items-center gap-1 text-emerald-600 dark:text-emerald-400">
                <CheckCircle2 className="w-3.5 h-3.5" /> Backend Online
              </span>
            ) : (
              <span className="flex items-center gap-1 text-rose-600 dark:text-rose-400">
                <AlertCircle className="w-3.5 h-3.5" /> Backend Offline
              </span>
            )}
          </div>
          <span className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">
            {isOk ? `${health?.latencyMs ?? 0}ms latency • /health` : "Make sure FastAPI is running on port 8000"}
          </span>
        </div>
      </div>

      <button
        onClick={fetchHealth}
        disabled={loading}
        className="ml-auto p-1.5 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200 transition-colors"
        title="Check health again"
      >
        <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
      </button>

      <a
        href={`${API_BASE_URL}/health`}
        target="_blank"
        rel="noopener noreferrer"
        className="p-1.5 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200 transition-colors"
        title="Open backend /health directly in browser"
      >
        <ExternalLink className="w-3.5 h-3.5" />
      </a>
    </div>
  );
}
