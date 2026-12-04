"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Sparkles,
  ArrowRight,
  Briefcase,
  TrendingUp,
  Palette,
  Server,
  Megaphone,
  DollarSign,
  ShieldCheck,
  CheckCircle2,
  FileCode,
  Layers,
  Cpu,
  BarChart3,
  ExternalLink,
} from "lucide-react";
import { HealthBadge } from "@/components/HealthBadge";
import { INITIAL_MOCK_PROJECTS } from "@/data/mockProjects";

const SAMPLE_PROMPTS = [
  "AI Copilot for commercial electric delivery van fleets to reduce peak charging tariffs",
  "Ambient medical voice scribe for outpatient clinics that drafts EHR progress notes",
  "Automated contract redlining tool for solo founders flagging uncapped indemnity traps",
  "B2B marketplace connecting local regenerative farms directly with restaurant chefs",
];

const AGENTS = [
  {
    id: "ceo",
    title: "1. CEO Agent",
    role: "Strategic Vision & Governance",
    desc: "Drafts the executive summary, defines unique value propositions, sets quarterly OKRs, and builds risk mitigation matrices.",
    icon: Briefcase,
    color: "from-amber-500/20 to-orange-500/10 text-amber-500 border-amber-500/20",
    badge: "Executive Lead",
  },
  {
    id: "market",
    title: "2. Market Research",
    role: "Market Intelligence & TAM",
    desc: "Calculates TAM / SAM / SOM projections, develops target customer personas, maps competitor moats, and detects macro tailwinds.",
    icon: TrendingUp,
    color: "from-blue-500/20 to-cyan-500/10 text-blue-500 border-blue-500/20",
    badge: "Data Driven",
  },
  {
    id: "product",
    title: "3. Product Designer",
    role: "UX Architecture & Scope",
    desc: "Defines MVP feature boundaries, charts step-by-step end-to-end user journeys, and establishes UX design principles.",
    icon: Palette,
    color: "from-emerald-500/20 to-teal-500/10 text-emerald-500 border-emerald-500/20",
    badge: "Product Scope",
  },
  {
    id: "architecture",
    title: "4. Software Architect",
    role: "Technical Infrastructure",
    desc: "Recommends battle-tested tech stacks, designs scalable system diagrams, outlines database schemas, and plans API security.",
    icon: Server,
    color: "from-purple-500/20 to-indigo-500/10 text-purple-500 border-purple-500/20",
    badge: "System Design",
  },
  {
    id: "marketing",
    title: "5. Marketing Agent",
    role: "Growth & Acquisition Loops",
    desc: "Formulates GTM launch strategies, identifies cost-effective acquisition channels with CAC estimates, and drafts positioning.",
    icon: Megaphone,
    color: "from-pink-500/20 to-rose-500/10 text-pink-500 border-pink-500/20",
    badge: "GTM & Growth",
  },
  {
    id: "finance",
    title: "6. Financial Planning",
    role: "Unit Economics & Runway",
    desc: "Models subscription pricing tiers, estimates LTV/CAC payback periods, forecasts 12-month MRR projections, and calculates runway.",
    icon: DollarSign,
    color: "from-yellow-500/20 to-amber-500/10 text-yellow-500 border-yellow-500/20",
    badge: "Pro-Forma",
  },
];

export default function HomePage() {
  const router = useRouter();
  const [ideaInput, setIdeaInput] = useState("");

  const handleStart = (e: React.FormEvent) => {
    e.preventDefault();
    if (ideaInput.trim()) {
      router.push(`/projects/new?idea=${encodeURIComponent(ideaInput.trim())}`);
    } else {
      router.push("/projects/new");
    }
  };

  const handleSelectPrompt = (prompt: string) => {
    setIdeaInput(prompt);
  };

  return (
    <div className="flex flex-col min-h-screen">
      {/* Hero Section */}
      <section className="relative overflow-hidden pt-12 pb-20 md:pt-20 md:pb-28 border-b border-slate-200/80 dark:border-slate-800/80">
        {/* Subtle background glow */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[350px] bg-gradient-to-tr from-indigo-500/10 via-violet-500/15 to-pink-500/5 blur-3xl -z-10 rounded-full pointer-events-none" />

        <div className="max-w-5xl mx-auto px-4 sm:px-6 text-center">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border border-indigo-200 dark:border-indigo-900/60 bg-indigo-50/60 dark:bg-indigo-950/40 text-xs font-semibold text-indigo-700 dark:text-indigo-300 mb-6 shadow-sm">
            <Sparkles className="w-3.5 h-3.5 text-indigo-500 animate-spin" />
            <span>Autonomous Multi-Agent Startup Architect</span>
            <span className="w-1 h-1 rounded-full bg-indigo-400" />
            <span className="text-slate-500 dark:text-slate-400">Powered by LangGraph & Gemini</span>
          </div>

          <h1 className="text-4xl sm:text-5xl md:text-6xl font-extrabold tracking-tight text-slate-900 dark:text-white max-w-4xl mx-auto leading-[1.15]">
            Turn a One-Sentence Idea into an{" "}
            <span className="bg-gradient-to-r from-indigo-600 via-violet-600 to-pink-600 dark:from-indigo-400 dark:via-violet-400 dark:to-pink-400 bg-clip-text text-transparent">
              Investor-Ready Blueprint
            </span>
          </h1>

          <p className="mt-5 text-lg sm:text-xl text-slate-600 dark:text-slate-300 max-w-2xl mx-auto font-normal leading-relaxed">
            Six specialized AI agents collaborate sequentially through an orchestrator to generate your CEO Strategy, Market TAM, UX Flows, Software Architecture, GTM Plan, and Financial Models.
          </p>

          {/* Interactive Startup Idea Input Box */}
          <div className="mt-10 max-w-2xl mx-auto">
            <form
              onSubmit={handleStart}
              className="p-2 sm:p-2.5 rounded-2xl border-2 border-indigo-500/20 dark:border-indigo-500/30 bg-white dark:bg-slate-900 shadow-xl shadow-indigo-500/10 focus-within:border-indigo-500 focus-within:ring-4 focus-within:ring-indigo-500/10 transition-all"
            >
              <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
                <div className="flex-1 flex items-center px-3 gap-2">
                  <Sparkles className="w-5 h-5 text-indigo-500 flex-shrink-0" />
                  <input
                    type="text"
                    value={ideaInput}
                    onChange={(e) => setIdeaInput(e.target.value)}
                    placeholder="Enter your startup idea (e.g. AI-powered fleet charging telemetry...)"
                    className="w-full py-2 bg-transparent text-sm sm:text-base text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none"
                  />
                </div>
                <button
                  type="submit"
                  className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl font-semibold text-sm text-white bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 shadow-md shadow-indigo-500/25 transition-all hover:scale-[1.01] active:scale-[0.99] flex-shrink-0"
                >
                  <span>Get Started</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </form>

            {/* Prompt Inspiration Pills */}
            <div className="mt-4 flex flex-wrap items-center justify-center gap-2 text-xs">
              <span className="text-slate-400 dark:text-slate-500 font-medium">Try an example:</span>
              {SAMPLE_PROMPTS.map((prompt, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => handleSelectPrompt(prompt)}
                  className="px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-800 bg-white/70 dark:bg-slate-900/60 text-slate-600 dark:text-slate-400 hover:text-indigo-600 dark:hover:text-indigo-400 hover:border-indigo-200 dark:hover:border-indigo-800 transition-colors text-left truncate max-w-[260px] sm:max-w-none"
                  title={prompt}
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>

          {/* Quick Stats / Highlights */}
          <div className="mt-12 flex flex-wrap items-center justify-center gap-6 sm:gap-10 text-sm text-slate-600 dark:text-slate-400">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
              <span>6 Coordinated AI Specialists</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
              <span>Pydantic Schema Validation</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
              <span>Zero Gemini Keys in Browser</span>
            </div>
          </div>
        </div>
      </section>

      {/* Live System Integration Section */}
      <section className="py-8 bg-slate-100/60 dark:bg-slate-900/40 border-b border-slate-200/80 dark:border-slate-800/80">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-100 dark:bg-indigo-950 flex items-center justify-center text-indigo-600 dark:text-indigo-400">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
                Connected to FastAPI Microservice Architecture
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Frontend communicates securely with Python backend via configurable environment variables.
              </p>
            </div>
          </div>
          <div className="flex-shrink-0">
            <HealthBadge />
          </div>
        </div>
      </section>

      {/* The 6 Autonomous Specialists Grid */}
      <section className="py-16 md:py-24 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-14">
          <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-600 dark:text-indigo-400 mb-2">
            Multi-Agent Orchestration
          </h2>
          <h3 className="text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight">
            Meet Your 6 Autonomous Co-Founders
          </h3>
          <p className="mt-3 text-slate-600 dark:text-slate-400 text-sm sm:text-base">
            Each specialist runs with tailored system prompts and passes verified Pydantic context to downstream agents.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {AGENTS.map((agent) => {
            const Icon = agent.icon;
            return (
              <div
                key={agent.id}
                className="group relative p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900/80 hover:border-indigo-500/50 dark:hover:border-indigo-500/50 shadow-sm hover:shadow-xl transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <div
                      className={`w-11 h-11 rounded-xl bg-gradient-to-tr ${agent.color} flex items-center justify-center border`}
                    >
                      <Icon className="w-5 h-5" />
                    </div>
                    <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                      {agent.badge}
                    </span>
                  </div>

                  <h4 className="text-lg font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">
                    {agent.title}
                  </h4>
                  <p className="text-xs font-semibold text-slate-400 dark:text-slate-500 mb-2.5">
                    {agent.role}
                  </p>
                  <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                    {agent.desc}
                  </p>
                </div>

                <div className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-xs text-indigo-600 dark:text-indigo-400 font-medium">
                  <span>Structured Output Schema</span>
                  <span className="font-mono text-[11px] text-slate-400">Pydantic v2</span>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Featured Preview Blueprints */}
      <section className="py-14 bg-slate-100/50 dark:bg-slate-900/30 border-y border-slate-200/80 dark:border-slate-800/80">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between mb-8 gap-4">
            <div>
              <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-600 dark:text-indigo-400 mb-1">
                Sample Ventures
              </h2>
              <h3 className="text-2xl font-bold text-slate-900 dark:text-white">
                Explore Pre-Generated Multi-Agent Blueprints
              </h3>
            </div>
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-1.5 text-sm font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
            >
              <span>View All in Dashboard</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {INITIAL_MOCK_PROJECTS.map((project) => (
              <div
                key={project.id}
                className="p-5 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900 shadow-sm hover:shadow-md transition-shadow flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-indigo-50 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300">
                      {project.industry}
                    </span>
                    <span className="text-[11px] text-slate-400 font-mono">
                      {project.createdAt}
                    </span>
                  </div>
                  <h4 className="text-base font-bold text-slate-900 dark:text-white mb-1.5">
                    {project.title}
                  </h4>
                  <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-3 mb-4 leading-relaxed">
                    {project.idea}
                  </p>
                </div>

                <div className="pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
                  <span className="text-[11px] text-slate-500 font-medium">
                    {project.budget}
                  </span>
                  <Link
                    href={`/projects/${project.id}`}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:text-indigo-700"
                  >
                    <span>Inspect Blueprint</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Footer Banner */}
      <section className="py-16 max-w-5xl mx-auto px-4 sm:px-6 text-center">
        <div className="p-8 sm:p-12 rounded-3xl bg-gradient-to-tr from-indigo-900 via-indigo-950 to-slate-950 text-white relative overflow-hidden shadow-2xl">
          <div className="relative z-10 max-w-2xl mx-auto">
            <h3 className="text-3xl font-extrabold tracking-tight mb-3">
              Ready to architect your next venture?
            </h3>
            <p className="text-slate-300 text-sm sm:text-base mb-8">
              Launch our 6 autonomous AI agents to construct your complete market strategy, tech architecture, and financial pro-forma.
            </p>
            <Link
              href="/projects/new"
              className="inline-flex items-center gap-2 px-7 py-3.5 rounded-xl font-bold text-slate-900 bg-white hover:bg-slate-100 shadow-lg shadow-black/20 transition-all hover:scale-105 active:scale-95"
            >
              <Sparkles className="w-4 h-4 text-indigo-600" />
              <span>Create Your Startup Blueprint</span>
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto py-8 border-t border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-950 text-slate-500 text-xs text-center">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p>© 2026 LaunchPilot AI — Semester 7 CSE Project. Built with Next.js, FastAPI & LangGraph.</p>
          <div className="flex items-center gap-4">
            <Link href="/dashboard" className="hover:text-slate-900 dark:hover:text-slate-200">
              Dashboard
            </Link>
            <Link href="/projects/new" className="hover:text-slate-900 dark:hover:text-slate-200">
              New Project
            </Link>
            <a
              href="http://localhost:8000/health"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-slate-900 dark:hover:text-slate-200 flex items-center gap-1"
            >
              <span>API Health</span>
              <ExternalLink className="w-3 h-3" />
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}
