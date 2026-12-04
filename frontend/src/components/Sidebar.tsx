"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  PlusCircle,
  FileText,
  Briefcase,
  TrendingUp,
  Palette,
  Server,
  Megaphone,
  DollarSign,
  Compass,
} from "lucide-react";
import { HealthBadge } from "./HealthBadge";

interface SidebarProps {
  currentProjectId?: string;
  activeTab?: string;
  onTabChange?: (tab: string) => void;
}

export function Sidebar({ currentProjectId, activeTab, onTabChange }: SidebarProps) {
  const pathname = usePathname();

  const agentTabs = [
    { id: "ceo", label: "CEO Agent", icon: Briefcase, color: "text-amber-500" },
    { id: "market", label: "Market Research", icon: TrendingUp, color: "text-blue-500" },
    { id: "product", label: "Product Designer", icon: Palette, color: "text-emerald-500" },
    { id: "architecture", label: "Software Architect", icon: Server, color: "text-purple-500" },
    { id: "marketing", label: "Marketing Agent", icon: Megaphone, color: "text-pink-500" },
    { id: "finance", label: "Financial Planning", icon: DollarSign, color: "text-yellow-500" },
  ];

  return (
    <aside className="w-64 flex-shrink-0 hidden lg:flex flex-col border-r border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-900/40 p-4 min-h-[calc(100vh-4rem)]">
      {/* Quick Navigation */}
      <div className="space-y-1 mb-6">
        <p className="px-3 text-[11px] font-semibold text-slate-400 dark:text-slate-500 uppercase tracking-wider mb-2">
          Workspace
        </p>
        <Link
          href="/dashboard"
          className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
            pathname === "/dashboard"
              ? "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-400 font-semibold"
              : "text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60"
          }`}
        >
          <LayoutDashboard className="w-4 h-4 text-indigo-500" />
          Dashboard
        </Link>
        <Link
          href="/projects/new"
          className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
            pathname === "/projects/new"
              ? "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-400 font-semibold"
              : "text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60"
          }`}
        >
          <PlusCircle className="w-4 h-4 text-emerald-500" />
          Create Project
        </Link>
        <Link
          href="/"
          className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
            pathname === "/"
              ? "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-400 font-semibold"
              : "text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60"
          }`}
        >
          <Compass className="w-4 h-4 text-amber-500" />
          Platform Overview
        </Link>
      </div>

      {/* Specialist Agent Tabs (when inside a project view or as general reference) */}
      <div className="space-y-1 mb-6 flex-1">
        <div className="flex items-center justify-between px-3 mb-2">
          <p className="text-[11px] font-semibold text-slate-400 dark:text-slate-500 uppercase tracking-wider">
            {currentProjectId ? "Blueprint Agents" : "Specialist Roster"}
          </p>
          <span className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 font-mono">
            6 Agents
          </span>
        </div>

        {agentTabs.map((agent) => {
          const Icon = agent.icon;
          const isTabActive = activeTab === agent.id;

          if (currentProjectId && onTabChange) {
            return (
              <button
                key={agent.id}
                onClick={() => onTabChange(agent.id)}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium transition-colors text-left ${
                  isTabActive
                    ? "bg-white dark:bg-slate-800 text-slate-900 dark:text-white shadow-sm border border-slate-200 dark:border-slate-700 font-semibold"
                    : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/50 hover:text-slate-900 dark:hover:text-slate-200"
                }`}
              >
                <div className="flex items-center gap-2.5 truncate">
                  <Icon className={`w-4 h-4 ${agent.color}`} />
                  <span className="truncate">{agent.label}</span>
                </div>
                {isTabActive && (
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 dark:bg-indigo-400" />
                )}
              </button>
            );
          }

          return (
            <div
              key={agent.id}
              className="flex items-center gap-2.5 px-3 py-1.5 text-xs text-slate-600 dark:text-slate-400"
            >
              <Icon className={`w-3.5 h-3.5 ${agent.color}`} />
              <span>{agent.label}</span>
            </div>
          );
        })}
      </div>

      {/* Backend Status footer widget */}
      <div className="pt-4 border-t border-slate-200 dark:border-slate-800 space-y-3">
        <p className="px-1 text-[11px] font-semibold text-slate-400 dark:text-slate-500 uppercase tracking-wider">
          System Status
        </p>
        <HealthBadge />
      </div>
    </aside>
  );
}
