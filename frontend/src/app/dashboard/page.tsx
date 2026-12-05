"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  PlusCircle,
  Search,
  Filter,
  Trash2,
  ArrowRight,
  Sparkles,
  Layers,
  CheckCircle2,
  AlertCircle,
  Clock,
  Compass,
  RefreshCw,
} from "lucide-react";
import { Sidebar } from "@/components/Sidebar";
import { ProtectedRoute } from "@/components/ProtectedRoute";
import { Project } from "@/types/project";
import { fetchProjects, deleteProjectApi } from "@/lib/api";
import { formatBudgetDisplay } from "@/lib/budget";

function DashboardContent() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedIndustry, setSelectedIndustry] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadProjects = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchProjects();
      setProjects(data);
    } catch (err: unknown) {
      const message =
        err instanceof Error
          ? err.message
          : "Failed to connect to FastAPI backend at /projects";
      setError(message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    const initialLoad = async () => {
      try {
        const data = await fetchProjects();
        if (active) {
          setProjects(data);
          setError(null);
        }
      } catch (err: unknown) {
        if (active) {
          const message =
            err instanceof Error
              ? err.message
              : "Failed to connect to FastAPI backend at /projects";
          setError(message);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };
    void initialLoad();
    return () => {
      active = false;
    };
  }, []);

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    e.preventDefault();
    if (confirm("Are you sure you want to delete this project?")) {
      try {
        await deleteProjectApi(id);
        setProjects((prev) => prev.filter((p) => p.id !== id));
      } catch (err: unknown) {
        alert(err instanceof Error ? err.message : "Failed to delete project");
      }
    }
  };

  const industries = [
    "all",
    ...Array.from(new Set(projects.map((p) => p.industry))),
  ];

  const filteredProjects = projects.filter((project) => {
    const matchesSearch =
      project.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      project.idea.toLowerCase().includes(searchQuery.toLowerCase()) ||
      project.industry.toLowerCase().includes(searchQuery.toLowerCase()) ||
      project.targetAudience.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesIndustry =
      selectedIndustry === "all" || project.industry === selectedIndustry;

    return matchesSearch && matchesIndustry;
  });

  return (
    <div className="flex flex-1 min-h-[calc(100vh-4rem)]">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full">
        {/* Page Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-200/80 dark:border-slate-800/80">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight">
                Venture Dashboard
              </h1>
              <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-100 dark:bg-indigo-950/70 text-indigo-700 dark:text-indigo-300 font-semibold">
                {projects.length} Blueprints
              </span>
            </div>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              Manage your AI-architected startups, review specialist agent reports, and export launch blueprints.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={loadProjects}
              disabled={loading}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-medium border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
              title="Refresh projects list"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
              <span>Refresh</span>
            </button>

            <Link
              href="/projects/new"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl font-semibold text-sm text-white bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 shadow-md shadow-indigo-500/20 transition-all hover:scale-[1.02] active:scale-[0.98]"
            >
              <PlusCircle className="w-4 h-4" />
              <span>Create Project</span>
            </Link>
          </div>
        </div>

        {/* Metric Cards Banner */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 my-6">
          <div className="p-4 rounded-xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900/60 shadow-sm">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Total Projects</span>
            <div className="mt-1 flex items-baseline justify-between">
              <span className="text-2xl font-bold text-slate-900 dark:text-white">{projects.length}</span>
              <Layers className="w-4 h-4 text-indigo-500" />
            </div>
          </div>

          <div className="p-4 rounded-xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900/60 shadow-sm">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Database Storage</span>
            <div className="mt-1 flex items-baseline justify-between">
              <span className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">SQLite</span>
              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
            </div>
          </div>

          <div className="p-4 rounded-xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900/60 shadow-sm">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Agent Roster</span>
            <div className="mt-1 flex items-baseline justify-between">
              <span className="text-2xl font-bold text-indigo-600 dark:text-indigo-400">6 Agents</span>
              <Sparkles className="w-4 h-4 text-indigo-500" />
            </div>
          </div>

          <div className="p-4 rounded-xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900/60 shadow-sm">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Pipeline State</span>
            <div className="mt-1 flex items-baseline justify-between">
              <span className="text-sm font-semibold text-slate-900 dark:text-slate-100">API Connected</span>
              <Clock className="w-4 h-4 text-emerald-500" />
            </div>
          </div>
        </div>

        {/* Search & Filter Toolbar */}
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 mb-6">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search by idea, title, or target market..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-4 py-2 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
            />
          </div>

          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-slate-400 hidden sm:block" />
            <select
              value={selectedIndustry}
              onChange={(e) => setSelectedIndustry(e.target.value)}
              aria-label="Filter by industry"
              className="px-3 py-2 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
            >
              {industries.map((ind) => (
                <option key={ind} value={ind}>
                  {ind === "all" ? "All Industries" : ind}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* LOADING STATE */}
        {loading && (
          <div className="py-24 text-center">
            <div className="inline-flex items-center justify-center p-3 rounded-full bg-indigo-50 dark:bg-indigo-950 mb-3 text-indigo-600 dark:text-indigo-400">
              <RefreshCw className="w-6 h-6 animate-spin" />
            </div>
            <h3 className="text-base font-bold text-slate-800 dark:text-slate-200">
              Loading Projects from FastAPI...
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              Querying SQLite database via GET /projects
            </p>
          </div>
        )}

        {/* ERROR STATE */}
        {!loading && error && (
          <div className="py-12 px-6 text-center border border-rose-200 dark:border-rose-900/60 bg-rose-50/50 dark:bg-rose-950/20 rounded-2xl">
            <AlertCircle className="w-10 h-10 text-rose-500 mx-auto mb-3" />
            <h3 className="text-base font-bold text-rose-900 dark:text-rose-200">
              Unable to Fetch Projects
            </h3>
            <p className="text-xs text-rose-700 dark:text-rose-300 mt-1 max-w-md mx-auto leading-relaxed">
              {error}
            </p>
            <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-2">
              Ensure FastAPI backend is running on <code>http://localhost:8000</code>.
            </p>
            <button
              onClick={loadProjects}
              className="mt-4 inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold text-white bg-rose-600 hover:bg-rose-700 transition-colors shadow-sm"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry Connection</span>
            </button>
          </div>
        )}

        {/* EMPTY STATE */}
        {!loading && !error && filteredProjects.length === 0 && (
          <div className="py-16 text-center border-2 border-dashed border-slate-200 dark:border-slate-800 rounded-2xl bg-white/40 dark:bg-slate-900/20">
            <Compass className="w-10 h-10 text-slate-300 dark:text-slate-600 mx-auto mb-3" />
            <h3 className="text-base font-bold text-slate-800 dark:text-slate-200">
              No projects found
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 max-w-sm mx-auto">
              {searchQuery || selectedIndustry !== "all"
                ? "Try adjusting your search query or industry filter to find projects."
                : "No startup projects saved in the SQLite database yet. Create your first blueprint to get started!"}
            </p>
            <Link
              href="/projects/new"
              className="mt-4 inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold text-white bg-indigo-600 hover:bg-indigo-700 transition-colors"
            >
              <PlusCircle className="w-3.5 h-3.5" />
              Create Project
            </Link>
          </div>
        )}

        {/* POPULATED PROJECTS GRID */}
        {!loading && !error && filteredProjects.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredProjects.map((project) => (
              <div
                key={project.id}
                className="group p-5 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900/80 shadow-sm hover:shadow-lg hover:border-indigo-500/40 dark:hover:border-indigo-500/40 transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 mb-2.5">
                    <div className="flex items-center gap-1.5 flex-wrap">
                      <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300">
                        {project.industry}
                      </span>
                      {project.isDemo || project.is_demo ? (
                        <span className="text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-amber-100 dark:bg-amber-950/70 text-amber-700 dark:text-amber-400">
                          Sample Demo
                        </span>
                      ) : project.execution_status === "failed" || project.status === "failed" ? (
                        <span className="text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-rose-100 dark:bg-rose-950/70 text-rose-700 dark:text-rose-400">
                          Paused
                        </span>
                      ) : project.execution_status === "in_progress" || project.status === "in_progress" ? (
                        <span className="text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-indigo-100 dark:bg-indigo-950/70 text-indigo-700 dark:text-indigo-400">
                          Running
                        </span>
                      ) : project.execution_status === "completed" || project.status === "completed" ? (
                        <span className="text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-emerald-100 dark:bg-emerald-950/70 text-emerald-700 dark:text-emerald-400">
                          Completed
                        </span>
                      ) : (
                        <span className="text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">
                          Ready
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-1 text-[11px] text-slate-400 font-mono">
                      <span>{project.createdAt}</span>
                    </div>
                  </div>

                  <Link href={`/projects/${project.id}`} className="block">
                    <h3 className="text-base font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors line-clamp-1 mb-1.5">
                      {project.title}
                    </h3>
                  </Link>

                  <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-2 leading-relaxed mb-4">
                    {project.idea}
                  </p>

                  {/* Metadata Chips */}
                  <div className="space-y-1.5 text-[11px] text-slate-500 dark:text-slate-400 bg-slate-50 dark:bg-slate-800/50 p-2.5 rounded-xl border border-slate-100 dark:border-slate-800 mb-4">
                    <div className="flex justify-between">
                      <span className="text-slate-400">Target Audience:</span>
                      <span className="font-medium text-slate-700 dark:text-slate-300 truncate max-w-[150px]">
                        {project.targetAudience}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Platform:</span>
                      <span className="font-medium text-slate-700 dark:text-slate-300 truncate max-w-[150px]">
                        {project.platform}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Budget:</span>
                      <span className="font-medium text-slate-700 dark:text-slate-300">
                        {formatBudgetDisplay(
                          project.budget,
                          project.budgetAmount ?? project.budget_amount,
                          project.budgetCurrency ?? project.budget_currency
                        )}
                      </span>
                    </div>
                  </div>

                  {/* 6 Agent Completion Badges */}
                  <div className="pt-2 mb-4">
                    <div className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
                      Agents Generated:
                    </div>
                    <div className="flex flex-wrap gap-1">
                      {[
                        { key: "ceo", label: "CEO" },
                        { key: "market", label: "Market" },
                        { key: "product", label: "Product" },
                        { key: "architecture", label: "Arch" },
                        { key: "marketing", label: "Growth" },
                        { key: "finance", label: "Finance" },
                      ].map((agent) => {
                        const blueprintRecord = (project.blueprint || {}) as unknown as Record<string, unknown>;
                        const isDone = Boolean(blueprintRecord[agent.key]);
                        return (
                          <span
                            key={agent.key}
                            className={`px-1.5 py-0.5 rounded text-[10px] font-medium border ${
                              isDone
                                ? "bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 border-emerald-200/50 dark:border-emerald-800/50"
                                : "bg-slate-100 dark:bg-slate-800 text-slate-400 border-slate-200/50 dark:border-slate-700/50"
                            }`}
                          >
                            {isDone ? `✓ ${agent.label}` : `⏳ ${agent.label}`}
                          </span>
                        );
                      })}
                    </div>
                  </div>
                </div>

                {/* Card Actions */}
                <div className="pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
                  {project.isDemo || project.is_demo ? (
                    <span className="text-[10px] font-medium text-slate-400 dark:text-slate-500 px-1">
                      Read-only demo
                    </span>
                  ) : (
                    <button
                      onClick={(e) => handleDelete(project.id, e)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/50 transition-colors"
                      title="Delete project"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  )}

                  <Link
                    href={`/projects/${project.id}`}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-white bg-indigo-600 hover:bg-indigo-700 shadow-sm transition-colors"
                  >
                    <span>View Blueprint</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

export default function DashboardPage() {
  return (
    <ProtectedRoute>
      <DashboardContent />
    </ProtectedRoute>
  );
}
