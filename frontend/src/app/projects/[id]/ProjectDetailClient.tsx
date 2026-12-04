"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Briefcase,
  TrendingUp,
  Palette,
  Server,
  Megaphone,
  DollarSign,
  ArrowLeft,
  Download,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
  Shield,
  ChevronRight,
  Copy,
  Check,
  Clock,
} from "lucide-react";
import { Sidebar } from "@/components/Sidebar";
import { Project, AgentTabId } from "@/types/project";
import { getProjectById } from "@/lib/storage";
import { fetchProjectById, exportProjectPdfApi, triggerProjectRunApi } from "@/lib/api";

interface ProjectDetailClientProps {
  id: string;
}

export default function ProjectDetailClient({ id }: ProjectDetailClientProps) {
  const [project, setProject] = useState<Project | null>(null);
  const [activeTab, setActiveTab] = useState<AgentTabId>("ceo");
  const [copied, setCopied] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [exportSuccess, setExportSuccess] = useState(false);
  const [exportError, setExportError] = useState<string | null>(null);
  const [retrying, setRetrying] = useState(false);
  const [retryMessage, setRetryMessage] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadProject = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchProjectById(id);
      setProject(data);
    } catch (err: unknown) {
      const fallback = getProjectById(id);
      if (fallback) {
        setProject(fallback);
      } else {
        setError(
          err instanceof Error
            ? err.message
            : "Failed to load project from database"
        );
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProject();
  }, [id]);

  const handleCopyLink = () => {
    if (typeof window !== "undefined") {
      navigator.clipboard.writeText(window.location.href);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleExportPdf = async () => {
    if (!project) return;
    setExporting(true);
    setExportError(null);
    setExportSuccess(false);
    try {
      await exportProjectPdfApi(project.id, project.title);
      setExportSuccess(true);
      setTimeout(() => setExportSuccess(false), 4000);
    } catch (err: unknown) {
      setExportError(
        err instanceof Error ? err.message : "Failed to export blueprint PDF"
      );
    } finally {
      setExporting(false);
    }
  };

  const handleRetryWorkflow = async () => {
    if (!project) return;
    setRetrying(true);
    setRetryMessage(null);
    try {
      await triggerProjectRunApi(project.id);
      setRetryMessage("Workflow started! Resuming from latest pending agent...");
      setTimeout(() => {
        loadProject();
        setRetrying(false);
      }, 3500);
    } catch (err: unknown) {
      setRetryMessage(
        err instanceof Error ? err.message : "Failed to trigger workflow retry"
      );
      setRetrying(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-1 items-center justify-center p-20 text-slate-500 text-sm">
        <Sparkles className="w-5 h-5 animate-spin mr-2 text-indigo-500" />
        Loading blueprint...
      </div>
    );
  }

  if (!project) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center p-20 text-center">
        <h2 className="text-xl font-bold text-slate-800 dark:text-slate-200">
          Project Not Found
        </h2>
        <p className="text-sm text-slate-500 mt-2 mb-6 max-w-md">
          {error || `The requested startup blueprint ID (${id}) does not exist in the database.`}
        </p>
        <div className="flex items-center gap-3">
          <button
            onClick={loadProject}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-medium border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
          >
            Retry Loading
          </button>
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold text-white bg-indigo-600 hover:bg-indigo-700"
          >
            <ArrowLeft className="w-4 h-4" /> Return to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const { blueprint } = project;

  const tabs: { id: AgentTabId; label: string; icon: React.ElementType; color: string }[] = [
    { id: "ceo", label: "CEO Agent", icon: Briefcase, color: "text-amber-500" },
    { id: "market", label: "Market Research", icon: TrendingUp, color: "text-blue-500" },
    { id: "product", label: "Product Designer", icon: Palette, color: "text-emerald-500" },
    { id: "architecture", label: "Software Architect", icon: Server, color: "text-purple-500" },
    { id: "marketing", label: "Marketing Agent", icon: Megaphone, color: "text-pink-500" },
    { id: "finance", label: "Financial Planning", icon: DollarSign, color: "text-yellow-500" },
  ];

  return (
    <div className="flex flex-1 min-h-[calc(100vh-4rem)]">
      {/* Sidebar with active tab synced */}
      <Sidebar
        currentProjectId={project.id}
        activeTab={activeTab}
        onTabChange={(tabId) => setActiveTab(tabId as AgentTabId)}
      />

      <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full">
        {/* Breadcrumb Header */}
        <div className="mb-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <Link href="/dashboard" className="hover:text-indigo-600 flex items-center gap-1">
              <ArrowLeft className="w-3.5 h-3.5" /> Dashboard
            </Link>
            <span>/</span>
            <span className="text-slate-800 dark:text-slate-200 font-medium truncate max-w-[200px]">
              {project.title}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleCopyLink}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-500" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copied ? "Link Copied" : "Share"}</span>
            </button>

            <button
              onClick={handleExportPdf}
              disabled={exporting}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg font-semibold text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 transition-colors shadow-sm"
            >
              {exporting ? (
                <Sparkles className="w-3.5 h-3.5 animate-spin" />
              ) : exportSuccess ? (
                <Check className="w-3.5 h-3.5 text-emerald-300" />
              ) : (
                <Download className="w-3.5 h-3.5" />
              )}
              <span>
                {exporting
                  ? "Generating PDF..."
                  : exportSuccess
                  ? "PDF Downloaded"
                  : "Export Blueprint PDF"}
              </span>
            </button>
          </div>
        </div>

        {/* Export Success Alert */}
        {exportSuccess && (
          <div className="mb-4 p-3 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-900 text-xs text-emerald-900 dark:text-emerald-200 flex items-center justify-between">
            <span className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
              <strong>PDF Export Complete:</strong> Your consolidated venture blueprint has been downloaded.
            </span>
            <button onClick={() => setExportSuccess(false)} className="text-emerald-500 hover:underline">
              Dismiss
            </button>
          </div>
        )}

        {/* Export Error Alert */}
        {exportError && (
          <div className="mb-4 p-3 rounded-xl bg-rose-50 dark:bg-rose-950/60 border border-rose-200 dark:border-rose-900 text-xs text-rose-900 dark:text-rose-200 flex items-center justify-between">
            <span className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-rose-500" />
              <strong>Export Failed:</strong> {exportError}
            </span>
            <button onClick={() => setExportError(null)} className="text-rose-500 hover:underline">
              Dismiss
            </button>
          </div>
        )}

        {/* Project Header Card */}
        <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm mb-6">
          <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
            <div className="space-y-2">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-indigo-50 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300">
                  {project.industry}
                </span>
                <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                  {project.platform}
                </span>
                <span className="text-xs text-slate-400 font-mono">
                  Created: {project.createdAt}
                </span>
                {project.isDemo && (
                  <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-amber-100 dark:bg-amber-950/70 text-amber-700 dark:text-amber-400">
                    Sample Blueprint
                  </span>
                )}
              </div>

              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight">
                {project.title}
              </h1>

              <p className="text-sm text-slate-600 dark:text-slate-400 max-w-3xl leading-relaxed">
                {project.idea}
              </p>
            </div>

            {/* Badges / Metrics Box */}
            <div className="flex md:flex-col items-center md:items-end justify-between gap-2 p-3 rounded-xl bg-slate-50 dark:bg-slate-800/50 border border-slate-100 dark:border-slate-800 text-xs">
              <div className="text-right">
                <span className="text-slate-400">Target Capital:</span>
                <p className="font-semibold text-slate-800 dark:text-slate-200">{project.budget}</p>
              </div>
              <div className="text-right">
                <span className="text-slate-400">Status:</span>
                {project.execution_status === "failed" || project.status === "failed" ? (
                  <p className="font-semibold text-rose-600 dark:text-rose-400 flex items-center gap-1 justify-end">
                    <AlertTriangle className="w-3.5 h-3.5" /> Workflow Paused
                  </p>
                ) : project.execution_status === "in_progress" || project.status === "in_progress" ? (
                  <p className="font-semibold text-indigo-600 dark:text-indigo-400 flex items-center gap-1 justify-end">
                    <Sparkles className="w-3.5 h-3.5 animate-spin" /> Agents Running
                  </p>
                ) : project.isDemo || project.is_demo ? (
                  <p className="font-semibold text-amber-600 dark:text-amber-400 flex items-center gap-1 justify-end">
                    <Shield className="w-3.5 h-3.5" /> Sample Demonstration
                  </p>
                ) : project.execution_status === "completed" || project.status === "completed" ? (
                  <p className="font-semibold text-emerald-600 dark:text-emerald-400 flex items-center gap-1 justify-end">
                    <CheckCircle2 className="w-3.5 h-3.5" /> 6 Agents Verified
                  </p>
                ) : (
                  <p className="font-semibold text-slate-600 dark:text-slate-400 flex items-center gap-1 justify-end">
                    <CheckCircle2 className="w-3.5 h-3.5 text-indigo-500" /> Blueprint Ready
                  </p>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Demonstration Mode Banner */}
        {(project.isDemo || project.is_demo) && (
          <div className="mb-6 p-4 rounded-2xl bg-amber-500/10 border border-amber-500/30 text-xs text-amber-900 dark:text-amber-200 flex items-start gap-3">
            <Shield className="w-4 h-4 text-amber-500 mt-0.5 flex-shrink-0" />
            <div>
              <strong className="font-semibold">Demonstration Mode (Pre-Verified Sample Blueprint):</strong>
              <p className="mt-0.5 text-amber-800 dark:text-amber-300 leading-relaxed">
                This project displays verified sample outputs across all 6 specialist agents for viva presentation. Live multi-agent execution runs separately through Google Gemini.
              </p>
            </div>
          </div>
        )}

        {/* Paused Workflow Banner */}
        {(project.execution_status === "failed" || project.status === "failed") && (
          <div className="mb-6 p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-xs text-rose-900 dark:text-rose-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-start gap-3">
              <AlertTriangle className="w-4 h-4 text-rose-500 mt-0.5 flex-shrink-0" />
              <div>
                <strong className="font-semibold">Workflow Paused (Rate Limit Cooldown):</strong>
                <p className="mt-0.5 text-rose-800 dark:text-rose-300 leading-relaxed">
                  Execution was paused due to Google Gemini free-tier rate limits. Completed agent outputs (CEO, Market Research) are saved in SQLite and viewable below.
                </p>
                {retryMessage && (
                  <p className="mt-1 font-semibold text-indigo-600 dark:text-indigo-400">
                    {retryMessage}
                  </p>
                )}
              </div>
            </div>
            <button
              onClick={handleRetryWorkflow}
              disabled={retrying}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold bg-rose-600 hover:bg-rose-700 text-white flex-shrink-0 transition-colors shadow-sm disabled:opacity-60"
            >
              {retrying ? <Sparkles className="w-3.5 h-3.5 animate-spin" /> : null}
              <span>{retrying ? "Retrying..." : "Retry Workflow"}</span>
            </button>
          </div>
        )}

        {/* 6 Tab Navigation Strip */}
        <div className="flex items-center gap-1 overflow-x-auto pb-2 mb-6 border-b border-slate-200/80 dark:border-slate-800/80">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold whitespace-nowrap transition-all ${
                  isActive
                    ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20"
                    : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60"
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? "text-white" : tab.color}`} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* PENDING AGENT FALLBACK (WHEN WORKFLOW PAUSED OR OUTPUT MISSING) */}
        {(!blueprint || !blueprint[activeTab]) && (
          <div className="p-10 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm text-center space-y-3">
            <div className="w-12 h-12 rounded-2xl bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-800 flex items-center justify-center mx-auto text-amber-500">
              <Clock className="w-6 h-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Agent Output Pending
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 max-w-md mx-auto leading-relaxed">
              This specialist agent has not generated output yet because workflow execution was paused due to rate limits or upstream cooldown. Real outputs for earlier agents (CEO, Market Research) are viewable in their respective tabs.
            </p>
            {(project.execution_status === "failed" || project.status === "failed") && (
              <button
                onClick={handleRetryWorkflow}
                disabled={retrying}
                className="mt-2 inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-700 text-white transition-colors shadow-sm disabled:opacity-60"
              >
                {retrying ? <Sparkles className="w-3.5 h-3.5 animate-spin" /> : null}
                <span>{retrying ? "Retrying Workflow..." : "Retry Execution"}</span>
              </button>
            )}
          </div>
        )}

        {/* TAB 1: CEO AGENT */}
        {activeTab === "ceo" && blueprint?.ceo && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h2 className="text-xs font-bold uppercase tracking-wider text-amber-500 mb-2 flex items-center gap-1.5">
                <Briefcase className="w-3.5 h-3.5" /> Executive Summary & Mission
              </h2>
              <p className="text-sm sm:text-base text-slate-700 dark:text-slate-300 leading-relaxed font-normal">
                {blueprint.ceo.executiveSummary}
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="p-6 rounded-2xl border border-rose-200/60 dark:border-rose-900/60 bg-rose-50/30 dark:bg-rose-950/20 shadow-sm">
                <h3 className="text-xs font-bold uppercase tracking-wider text-rose-600 dark:text-rose-400 mb-2">
                  The Problem
                </h3>
                <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
                  {blueprint.ceo.problemStatement}
                </p>
              </div>

              <div className="p-6 rounded-2xl border border-emerald-200/60 dark:border-emerald-900/60 bg-emerald-50/30 dark:bg-emerald-950/20 shadow-sm">
                <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400 mb-2">
                  The Solution Overview
                </h3>
                <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
                  {blueprint.ceo.solutionOverview}
                </p>
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-indigo-600 dark:text-indigo-400 mb-3">
                Core Value Propositions
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {blueprint.ceo.valueProposition.map((prop, i) => (
                  <div key={i} className="flex items-start gap-2.5 p-3 rounded-xl bg-slate-50 dark:bg-slate-800/50 border border-slate-100 dark:border-slate-800 text-xs sm:text-sm text-slate-700 dark:text-slate-300">
                    <CheckCircle2 className="w-4 h-4 text-emerald-500 flex-shrink-0 mt-0.5" />
                    <span>{prop}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Quarterly Strategic Objectives & Target KPIs
              </h3>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead>
                    <tr className="border-b border-slate-100 dark:border-slate-800 text-slate-400 font-semibold uppercase tracking-wider text-[11px]">
                      <th className="pb-3 w-32">Horizon</th>
                      <th className="pb-3">Strategic Goal</th>
                      <th className="pb-3">Target KPI</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {blueprint.ceo.strategicObjectives.map((obj, i) => (
                      <tr key={i} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                        <td className="py-3 font-semibold text-indigo-600 dark:text-indigo-400">{obj.quarter}</td>
                        <td className="py-3 text-slate-800 dark:text-slate-200">{obj.goal}</td>
                        <td className="py-3 text-slate-600 dark:text-slate-400">{obj.kpi}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-500" />
                Strategic Risk & Mitigation Matrix
              </h3>
              <div className="space-y-3">
                {blueprint.ceo.riskMitigationMatrix.map((item, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs sm:text-sm">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-slate-900 dark:text-white">{item.risk}</span>
                        <span
                          className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                            item.severity === "High"
                              ? "bg-rose-100 text-rose-700 dark:bg-rose-950 dark:text-rose-400"
                              : item.severity === "Medium"
                              ? "bg-amber-100 text-amber-700 dark:bg-amber-950 dark:text-amber-400"
                              : "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-400"
                          }`}
                        >
                          {item.severity} Risk
                        </span>
                      </div>
                      <p className="text-slate-600 dark:text-slate-400 text-xs">
                        <strong className="text-slate-700 dark:text-slate-300">Mitigation:</strong> {item.mitigation}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: MARKET RESEARCH */}
        {activeTab === "market" && blueprint?.market && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h2 className="text-xs font-bold uppercase tracking-wider text-blue-500 mb-4 flex items-center gap-1.5">
                <TrendingUp className="w-3.5 h-3.5" /> Market Size Estimation (TAM / SAM / SOM)
              </h2>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-4">
                <div className="p-4 rounded-xl bg-blue-50/50 dark:bg-blue-950/30 border border-blue-200/60 dark:border-blue-900/60 text-center">
                  <span className="text-xs font-semibold text-blue-600 dark:text-blue-400 uppercase">
                    TAM (Total Addressable)
                  </span>
                  <div className="text-2xl font-extrabold text-slate-900 dark:text-white mt-1">
                    {blueprint.market.marketSize.tam}
                  </div>
                </div>

                <div className="p-4 rounded-xl bg-indigo-50/50 dark:bg-indigo-950/30 border border-indigo-200/60 dark:border-indigo-900/60 text-center">
                  <span className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 uppercase">
                    SAM (Serviceable Addressable)
                  </span>
                  <div className="text-2xl font-extrabold text-slate-900 dark:text-white mt-1">
                    {blueprint.market.marketSize.sam}
                  </div>
                </div>

                <div className="p-4 rounded-xl bg-emerald-50/50 dark:bg-emerald-950/30 border border-emerald-200/60 dark:border-emerald-900/60 text-center">
                  <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 uppercase">
                    SOM (Serviceable Obtainable)
                  </span>
                  <div className="text-2xl font-extrabold text-slate-900 dark:text-white mt-1">
                    {blueprint.market.marketSize.som}
                  </div>
                </div>
              </div>

              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                {blueprint.market.marketSize.description}
              </p>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Target Customer Personas & Ideal Profile
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {blueprint.market.customerPersonas.map((persona, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 space-y-3">
                    <div>
                      <h4 className="text-sm font-bold text-slate-900 dark:text-white">{persona.name}</h4>
                      <p className="text-xs text-indigo-600 dark:text-indigo-400">{persona.role}</p>
                    </div>

                    <div className="space-y-1">
                      <span className="text-[11px] font-semibold text-slate-400 uppercase">Pain Points:</span>
                      <ul className="list-disc list-inside text-xs text-slate-600 dark:text-slate-400 space-y-0.5">
                        {persona.painPoints.map((pt, pIdx) => (
                          <li key={pIdx}>{pt}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="pt-2 border-t border-slate-100 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-300">
                      <strong>Buying Motivation:</strong> {persona.buyingMotivation}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Competitor Analysis & Differentiators
              </h3>
              <div className="space-y-4">
                {blueprint.market.competitors.map((comp, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/20 text-xs sm:text-sm space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-slate-900 dark:text-white">{comp.name}</span>
                        <span className="text-[10px] px-2 py-0.5 rounded bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300">
                          {comp.type} Competitor
                        </span>
                      </div>
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                      <div>
                        <strong className="text-slate-500">Strengths:</strong> {comp.strengths}
                      </div>
                      <div>
                        <strong className="text-slate-500">Weaknesses:</strong> {comp.weaknesses}
                      </div>
                    </div>
                    <div className="p-2 rounded-lg bg-indigo-50 dark:bg-indigo-950/40 text-indigo-900 dark:text-indigo-200 text-xs font-medium border border-indigo-100 dark:border-indigo-900/60">
                      <strong>Our Edge:</strong> {comp.ourDifferentiator}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-3">
                Key Industry Tailwinds & Macro Drivers
              </h3>
              <ul className="space-y-2 text-xs sm:text-sm text-slate-700 dark:text-slate-300">
                {blueprint.market.marketTailwinds.map((tw, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-blue-500 flex-shrink-0 mt-0.5" />
                    <span>{tw}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* TAB 3: PRODUCT DESIGNER */}
        {activeTab === "product" && blueprint?.product && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h2 className="text-xs font-bold uppercase tracking-wider text-emerald-500 mb-2 flex items-center gap-1.5">
                <Palette className="w-3.5 h-3.5" /> Product Philosophy & UX Principles
              </h2>
              <p className="text-sm sm:text-base text-slate-700 dark:text-slate-300 leading-relaxed font-normal">
                {blueprint.product.corePhilosophy}
              </p>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                MVP Feature Specifications
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {blueprint.product.mvpFeatures.map((feat, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-sm text-slate-900 dark:text-white">{feat.feature}</span>
                      <span
                        className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                          feat.priority === "Must Have"
                            ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300"
                            : "bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-300"
                        }`}
                      >
                        {feat.priority}
                      </span>
                    </div>
                    <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                      {feat.description}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                End-to-End User Journey Flow
              </h3>
              <div className="relative pl-6 space-y-6 before:absolute before:left-2.5 before:top-2 before:bottom-2 before:w-0.5 before:bg-indigo-200 dark:before:bg-indigo-900">
                {blueprint.product.userJourney.map((step, i) => (
                  <div key={i} className="relative space-y-1">
                    <span className="absolute -left-6 top-1 w-5 h-5 rounded-full bg-indigo-600 text-white flex items-center justify-center text-[10px] font-bold">
                      {step.step}
                    </span>
                    <h4 className="text-sm font-bold text-slate-900 dark:text-white">{step.title}</h4>
                    <p className="text-xs text-slate-600 dark:text-slate-400">
                      <strong className="text-slate-700 dark:text-slate-300">User Action:</strong> {step.userAction}
                    </p>
                    <p className="text-xs text-indigo-600 dark:text-indigo-400">
                      <strong className="text-slate-700 dark:text-slate-300">System Response:</strong> {step.systemResponse}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-3">
                Post-MVP V2 Roadmap Items
              </h3>
              <ul className="space-y-2 text-xs sm:text-sm text-slate-700 dark:text-slate-300">
                {blueprint.product.v2Roadmap.map((item, i) => (
                  <li key={i} className="flex items-center gap-2">
                    <ChevronRight className="w-4 h-4 text-emerald-500 flex-shrink-0" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* TAB 4: SOFTWARE ARCHITECT */}
        {activeTab === "architecture" && blueprint?.architecture && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h2 className="text-xs font-bold uppercase tracking-wider text-purple-500 mb-2 flex items-center gap-1.5">
                <Server className="w-3.5 h-3.5" /> High-Level System Architecture
              </h2>
              <p className="text-sm sm:text-base text-slate-700 dark:text-slate-300 leading-relaxed font-normal">
                {blueprint.architecture.architectureSummary}
              </p>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Recommended Production Technology Stack
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {blueprint.architecture.techStack.map((tech, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 space-y-1.5">
                    <span className="text-[11px] font-semibold text-purple-600 dark:text-purple-400 uppercase tracking-wider">
                      {tech.category}
                    </span>
                    <h4 className="text-sm font-bold text-slate-900 dark:text-white">{tech.recommendation}</h4>
                    <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                      {tech.rationale}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Core Microservices & Protocols
              </h3>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead>
                    <tr className="border-b border-slate-100 dark:border-slate-800 text-slate-400 font-semibold uppercase tracking-wider text-[11px]">
                      <th className="pb-3 w-48">Service Name</th>
                      <th className="pb-3">Functional Responsibility</th>
                      <th className="pb-3 w-32">Protocol</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {blueprint.architecture.coreServices.map((svc, i) => (
                      <tr key={i} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                        <td className="py-3 font-semibold text-slate-900 dark:text-white">{svc.service}</td>
                        <td className="py-3 text-slate-600 dark:text-slate-400">{svc.purpose}</td>
                        <td className="py-3 font-mono text-[11px] text-indigo-600 dark:text-indigo-400">{svc.protocol}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Relational Database Entity Schema (Preview)
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {blueprint.architecture.databaseSchemaPreview.map((tbl, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/40">
                    <span className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400 block mb-2">
                      Table: {tbl.table}
                    </span>
                    <ul className="text-[11px] font-mono text-slate-600 dark:text-slate-400 space-y-1">
                      {tbl.keyFields.map((f, fIdx) => (
                        <li key={fIdx} className="flex items-center gap-1">
                          <span className="text-slate-300 dark:text-slate-600">•</span>
                          <span>{f}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
                <Shield className="w-4 h-4 text-purple-500" />
                Security, Auth & Scalability Architecture
              </h3>
              <ul className="space-y-2 text-xs sm:text-sm text-slate-700 dark:text-slate-300">
                {blueprint.architecture.securityAndScalability.map((sec, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-purple-500 flex-shrink-0 mt-0.5" />
                    <span>{sec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* TAB 5: MARKETING */}
        {activeTab === "marketing" && blueprint?.marketing && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h2 className="text-xs font-bold uppercase tracking-wider text-pink-500 mb-2 flex items-center gap-1.5">
                <Megaphone className="w-3.5 h-3.5" /> Positioning Statement & GTM Strategy
              </h2>
              <p className="text-sm sm:text-base text-slate-700 dark:text-slate-300 leading-relaxed font-normal mb-4">
                &ldquo;{blueprint.marketing.positioningStatement}&rdquo;
              </p>
              <div className="p-4 rounded-xl bg-pink-50/40 dark:bg-pink-950/20 border border-pink-200/60 dark:border-pink-900/60 text-xs sm:text-sm text-pink-900 dark:text-pink-200">
                <strong>GTM Approach:</strong> {blueprint.marketing.goBorderStrategy}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Customer Acquisition Channels & Unit CAC
              </h3>
              <div className="space-y-4">
                {blueprint.marketing.acquisitionChannels.map((ch, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs sm:text-sm">
                    <div className="space-y-1">
                      <h4 className="font-bold text-slate-900 dark:text-white">{ch.channel}</h4>
                      <p className="text-xs text-slate-600 dark:text-slate-400">{ch.strategy}</p>
                    </div>
                    <div className="flex sm:flex-col items-center sm:items-end justify-between sm:justify-center gap-1 flex-shrink-0 text-right">
                      <span className="text-[11px] font-mono font-bold text-emerald-600 dark:text-emerald-400">
                        CAC: {ch.expectedCac}
                      </span>
                      <span className="text-[11px] text-slate-400">{ch.timeframe}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                0-90 Day Launch Timeline
              </h3>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead>
                    <tr className="border-b border-slate-100 dark:border-slate-800 text-slate-400 font-semibold uppercase tracking-wider text-[11px]">
                      <th className="pb-3 w-32">Timeframe</th>
                      <th className="pb-3">Primary Marketing Activity</th>
                      <th className="pb-3">Target Deliverable</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {blueprint.marketing.launchMilestones.map((ms, i) => (
                      <tr key={i} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                        <td className="py-3 font-semibold text-pink-600 dark:text-pink-400">{ms.week}</td>
                        <td className="py-3 text-slate-800 dark:text-slate-200">{ms.activity}</td>
                        <td className="py-3 text-slate-600 dark:text-slate-400">{ms.deliverable}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-3">
                Viral & Content Growth Loops
              </h3>
              <ul className="space-y-2 text-xs sm:text-sm text-slate-700 dark:text-slate-300">
                {blueprint.marketing.contentGrowthLoops.map((loop, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-pink-500 flex-shrink-0 mt-0.5" />
                    <span>{loop}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* TAB 6: FINANCE */}
        {activeTab === "finance" && blueprint?.finance && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h2 className="text-xs font-bold uppercase tracking-wider text-yellow-500 mb-2 flex items-center gap-1.5">
                <DollarSign className="w-3.5 h-3.5" /> Monetization & Unit Economics
              </h2>
              <p className="text-sm sm:text-base text-slate-700 dark:text-slate-300 leading-relaxed font-normal">
                {blueprint.finance.monetizationModel}
              </p>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Packaging & Pricing Architecture
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {blueprint.finance.pricingTiers.map((tier, i) => (
                  <div
                    key={i}
                    className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 flex flex-col justify-between"
                  >
                    <div>
                      <span className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                        {tier.tier}
                      </span>
                      <div className="text-2xl font-black text-indigo-600 dark:text-indigo-400 my-2">
                        {tier.price}
                      </div>
                      <p className="text-[11px] text-slate-500 mb-4">
                        For {tier.targetAudience}
                      </p>
                      <ul className="space-y-2 text-xs text-slate-600 dark:text-slate-400">
                        {tier.features.map((feat, fIdx) => (
                          <li key={fIdx} className="flex items-start gap-1.5">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 flex-shrink-0 mt-0.5" />
                            <span>{feat}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                Core Unit Economics Metrics
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {blueprint.finance.unitEconomics.map((econ, i) => (
                  <div key={i} className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/40 dark:bg-slate-800/40">
                    <span className="text-xs text-slate-500 dark:text-slate-400 block truncate">
                      {econ.metric}
                    </span>
                    <div className="text-xl font-extrabold text-slate-900 dark:text-white mt-1">
                      {econ.projectedValue}
                    </div>
                    <p className="text-[11px] text-slate-400 mt-1">{econ.context}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-4">
                12-Month Projected Growth Trajectory
              </h3>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs sm:text-sm">
                  <thead>
                    <tr className="border-b border-slate-100 dark:border-slate-800 text-slate-400 font-semibold uppercase tracking-wider text-[11px]">
                      <th className="pb-3">Milestone Month</th>
                      <th className="pb-3">Active Accounts</th>
                      <th className="pb-3">Projected MRR</th>
                      <th className="pb-3">Monthly Burn Rate</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {blueprint.finance.monthlyProjections.map((row, i) => (
                      <tr key={i} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                        <td className="py-3 font-semibold text-slate-900 dark:text-white">{row.month}</td>
                        <td className="py-3 font-mono text-slate-600 dark:text-slate-400">{row.users.toLocaleString()}</td>
                        <td className="py-3 font-mono font-semibold text-emerald-600 dark:text-emerald-400">{row.mrr}</td>
                        <td className="py-3 font-mono text-slate-600 dark:text-slate-400">{row.burnRate}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="p-6 rounded-2xl border border-indigo-200/70 dark:border-indigo-900/60 bg-indigo-50/40 dark:bg-indigo-950/30 shadow-sm space-y-3">
              <h3 className="text-xs font-bold uppercase tracking-wider text-indigo-700 dark:text-indigo-300">
                Runway, Capital Requirement & Breakeven Horizon
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs sm:text-sm">
                <div>
                  <span className="text-slate-500 block">Estimated Runway:</span>
                  <p className="font-semibold text-slate-900 dark:text-white mt-0.5">
                    {blueprint.finance.runwayAndBreakeven.estimatedRunway}
                  </p>
                </div>
                <div>
                  <span className="text-slate-500 block">Breakeven Horizon:</span>
                  <p className="font-semibold text-slate-900 dark:text-white mt-0.5">
                    {blueprint.finance.runwayAndBreakeven.breakevenHorizon}
                  </p>
                </div>
                <div>
                  <span className="text-slate-500 block">Initial Capital Need:</span>
                  <p className="font-semibold text-slate-900 dark:text-white mt-0.5">
                    {blueprint.finance.runwayAndBreakeven.capitalRequirement}
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
