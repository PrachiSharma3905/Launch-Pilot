"use client";

import React, { useState, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import {
  Sparkles,
  ArrowRight,
  ArrowLeft,
  Database,
} from "lucide-react";
import { Sidebar } from "@/components/Sidebar";
import {
  IndustryType,
  PlatformType,
  BudgetType,
  ProjectFormData,
} from "@/types/project";
import { createProjectApi } from "@/lib/api";

const INDUSTRIES: IndustryType[] = [
  "B2B SaaS",
  "FinTech",
  "HealthTech",
  "AI & Developer Tools",
  "E-Commerce & Retail",
  "EdTech",
  "Climate & CleanTech",
  "Logistics & Supply Chain",
  "Other",
];

const PLATFORMS: PlatformType[] = [
  "Web Application (SaaS)",
  "Mobile App (iOS & Android)",
  "Cross-Platform",
  "API & Headless Service",
  "Browser Extension",
  "Desktop Software",
];

const BUDGETS: BudgetType[] = [
  "< $10,000 (Bootstrapped)",
  "$10,000 - $50,000 (Pre-Seed / Angel)",
  "$50,000 - $250,000 (Seed Funded)",
  "$250,000+ (Series A / Venture)",
];

function NewProjectFormContent() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [formData, setFormData] = useState<ProjectFormData>({
    title: "",
    idea: "",
    industry: "B2B SaaS",
    targetAudience: "",
    budget: "$10,000 - $50,000 (Pre-Seed / Angel)",
    platform: "Web Application (SaaS)",
  });

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const prefillIdea = searchParams.get("idea");
    if (prefillIdea) {
      setFormData((prev) => ({
        ...prev,
        idea: prefillIdea,
        title: prev.title || prefillIdea.slice(0, 32) + "...",
      }));
    }
  }, [searchParams]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.idea.trim()) {
      setError("Please describe your startup idea.");
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      const generatedTitle =
        formData.title.trim() ||
        formData.idea.split(" ").slice(0, 4).join(" ") + " AI";

      const created = await createProjectApi({
        ...formData,
        title: generatedTitle,
      });

      router.push(`/projects/${created.id}`);
    } catch (err: unknown) {
      const msg =
        err instanceof Error
          ? err.message
          : "Failed to create project on FastAPI backend. Please check your connection.";
      setError(msg);
      setIsSubmitting(false);
    }
  };

  return (
    <div className="flex flex-1 min-h-[calc(100vh-4rem)]">
      <Sidebar />

      <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-4xl mx-auto w-full">
        {/* Breadcrumb Navigation */}
        <div className="mb-6 flex items-center gap-2 text-xs text-slate-500">
          <Link href="/dashboard" className="hover:text-indigo-600 flex items-center gap-1">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Dashboard
          </Link>
          <span>/</span>
          <span className="text-slate-800 dark:text-slate-200 font-medium">New Venture Blueprint</span>
        </div>

        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-1">
            <div className="w-8 h-8 rounded-lg bg-indigo-100 dark:bg-indigo-950 flex items-center justify-center text-indigo-600 dark:text-indigo-400">
              <Sparkles className="w-4 h-4" />
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight">
              Create New Startup Venture
            </h1>
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Provide the foundational parameters of your startup idea. Our 6 specialist AI agents will generate a comprehensive strategic and technical blueprint.
          </p>
        </div>

        {/* Database Persistence Notice */}
        <div className="mb-8 p-3.5 rounded-xl border border-indigo-200/70 dark:border-indigo-900/60 bg-indigo-50/50 dark:bg-indigo-950/40 text-xs text-indigo-900 dark:text-indigo-200 flex items-start gap-3">
          <Database className="w-4 h-4 text-indigo-600 dark:text-indigo-400 flex-shrink-0 mt-0.5" />
          <div className="space-y-1">
            <p className="font-semibold">FastAPI Database Persistence Connected:</p>
            <p className="text-slate-600 dark:text-slate-400 leading-relaxed">
              When submitted, this venture will be validated by Pydantic and persisted directly to the SQLite database via <code>POST /projects</code>.
            </p>
          </div>
        </div>

        {error && (
          <div className="mb-6 p-3 rounded-xl bg-rose-50 dark:bg-rose-950/60 border border-rose-200 dark:border-rose-900 text-xs text-rose-700 dark:text-rose-300">
            {error}
          </div>
        )}

        {/* Main Form */}
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-slate-900/80 shadow-sm space-y-6">
            {/* Title / Name */}
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5">
                Startup Name / Project Title (Optional)
              </label>
              <input
                type="text"
                placeholder="e.g. EcoFleet Intelligence (leave blank to auto-generate)"
                value={formData.title}
                onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
              />
            </div>

            {/* Idea Description */}
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  Startup Idea & Core Value Proposition <span className="text-rose-500">*</span>
                </label>
                <span className="text-[11px] text-slate-400">
                  {formData.idea.length} characters
                </span>
              </div>
              <textarea
                rows={4}
                required
                placeholder="Describe what problem you are solving, who you are solving it for, and what your unique approach or mechanism is..."
                value={formData.idea}
                onChange={(e) => setFormData({ ...formData, idea: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
              />
            </div>

            {/* Industry & Platform Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Industry */}
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5">
                  Industry / Sector <span className="text-rose-500">*</span>
                </label>
                <select
                  value={formData.industry}
                  onChange={(e) => setFormData({ ...formData, industry: e.target.value as IndustryType })}
                  className="w-full px-3.5 py-2.5 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
                >
                  {INDUSTRIES.map((ind) => (
                    <option key={ind} value={ind}>
                      {ind}
                    </option>
                  ))}
                </select>
              </div>

              {/* Preferred Platform */}
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5">
                  Preferred Platform <span className="text-rose-500">*</span>
                </label>
                <select
                  value={formData.platform}
                  onChange={(e) => setFormData({ ...formData, platform: e.target.value as PlatformType })}
                  className="w-full px-3.5 py-2.5 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
                >
                  {PLATFORMS.map((plat) => (
                    <option key={plat} value={plat}>
                      {plat}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Target Audience */}
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5">
                Target Audience & Ideal Customer Profile (ICP)
              </label>
              <input
                type="text"
                placeholder="e.g. Mid-sized urban logistics fleet managers (10-150 vehicles), Solo B2B SaaS founders"
                value={formData.targetAudience}
                onChange={(e) => setFormData({ ...formData, targetAudience: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
              />
            </div>

            {/* Budget Range */}
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-2">
                Initial Budget / Capital Stage <span className="text-rose-500">*</span>
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {BUDGETS.map((b) => (
                  <label
                    key={b}
                    className={`flex items-center gap-2.5 p-3 rounded-xl border cursor-pointer transition-all ${
                      formData.budget === b
                        ? "border-indigo-600 bg-indigo-50/50 dark:bg-indigo-950/50 text-indigo-950 dark:text-indigo-100 font-medium"
                        : "border-slate-200 dark:border-slate-800 bg-slate-50/30 dark:bg-slate-950/30 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/40"
                    }`}
                  >
                    <input
                      type="radio"
                      name="budget"
                      value={b}
                      checked={formData.budget === b}
                      onChange={() => setFormData({ ...formData, budget: b })}
                      className="text-indigo-600 focus:ring-indigo-500"
                    />
                    <span className="text-xs">{b}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>

          {/* Submit Action Button */}
          <div className="flex items-center justify-end gap-3 pt-2">
            <Link
              href="/dashboard"
              className="px-5 py-2.5 rounded-xl text-sm font-semibold text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={isSubmitting}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl text-sm font-semibold text-white bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 shadow-md shadow-indigo-500/25 transition-all hover:scale-[1.02] active:scale-[0.98] disabled:opacity-50"
            >
              {isSubmitting ? (
                <>
                  <Sparkles className="w-4 h-4 animate-spin" />
                  <span>Saving to SQLite Database...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Generate Launch Blueprint</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}

export default function NewProjectPage() {
  return (
    <Suspense fallback={<div className="p-10 text-center text-sm text-slate-500">Loading form...</div>}>
      <NewProjectFormContent />
    </Suspense>
  );
}
