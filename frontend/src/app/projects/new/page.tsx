"use client";

import React, { useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import {
  Sparkles,
  ArrowRight,
  ArrowLeft,
} from "lucide-react";
import { Sidebar } from "@/components/Sidebar";
import { ProtectedRoute } from "@/components/ProtectedRoute";
import { CurrencySelector } from "@/components/CurrencySelector";
import {
  IndustryType,
  PredefinedIndustryType,
  PlatformType,
  ProjectFormData,
} from "@/types/project";
import { createProjectApi } from "@/lib/api";
import { formatCurrencyAmount, parseBudgetInput } from "@/lib/budget";
import {
  DEFAULT_CURRENCY,
  getCurrencyMeta,
  isValidIsoCurrencyCode,
} from "@/lib/currencies";

const INDUSTRIES: PredefinedIndustryType[] = [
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

function validateCustomIndustry(value: string): string | null {
  const trimmed = value.trim();
  if (!trimmed) {
    return "Please specify your industry when 'Other' is selected.";
  }
  if (trimmed.toLowerCase() === "other") {
    return "Please enter a specific industry name rather than 'Other'.";
  }
  if (trimmed.length < 2) {
    return "Custom industry must be at least 2 characters.";
  }
  if (trimmed.length > 100) {
    return "Custom industry must be 100 characters or fewer.";
  }
  return null;
}

const PLATFORMS: PlatformType[] = [
  "Web Application (SaaS)",
  "Mobile App (iOS & Android)",
  "Cross-Platform",
  "API & Headless Service",
  "Browser Extension",
  "Desktop Software",
];

function NewProjectFormContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const prefillIdea = searchParams.get("idea") || "";

  const [formData, setFormData] = useState<{
    title: string;
    idea: string;
    industry: IndustryType;
    targetAudience: string;
    platform: PlatformType;
  }>(() => ({
    title: prefillIdea ? prefillIdea.slice(0, 32) + "..." : "",
    idea: prefillIdea,
    industry: "B2B SaaS",
    targetAudience: "",
    platform: "Web Application (SaaS)",
  }));

  const [budgetInput, setBudgetInput] = useState("");
  const [currency, setCurrency] = useState<string>(DEFAULT_CURRENCY);
  const [budgetError, setBudgetError] = useState<string | null>(null);
  const [customIndustry, setCustomIndustry] = useState("");
  const [industryError, setIndustryError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectedCurrencyMeta = getCurrencyMeta(currency);
  const isOtherIndustry = formData.industry === "Other";

  const handleIndustrySelect = (nextIndustry: PredefinedIndustryType) => {
    setFormData((prev) => ({ ...prev, industry: nextIndustry }));
    if (nextIndustry !== "Other") {
      setCustomIndustry("");
      setIndustryError(null);
    }
  };

  const handleCustomIndustryChange = (value: string) => {
    setCustomIndustry(value);
    if (industryError && validateCustomIndustry(value) === null) {
      setIndustryError(null);
    }
  };

  const handleCustomIndustryBlur = () => {
    if (!isOtherIndustry) return;
    setIndustryError(validateCustomIndustry(customIndustry));
  };

  const handleBudgetChange = (value: string) => {
    setBudgetInput(value);
    if (budgetError) {
      const check = parseBudgetInput(value, currency);
      if (check.valid) {
        setBudgetError(null);
      }
    }
  };

  const handleBudgetBlur = () => {
    if (!budgetInput.trim()) {
      setBudgetError("Estimated budget is required.");
      return;
    }
    const check = parseBudgetInput(budgetInput, currency);
    setBudgetError(check.valid ? null : check.error || "Invalid budget amount.");
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.idea.trim()) {
      setError("Please describe your startup idea.");
      return;
    }

    let resolvedIndustry: IndustryType = formData.industry;
    if (isOtherIndustry) {
      const customErr = validateCustomIndustry(customIndustry);
      if (customErr) {
        setIndustryError(customErr);
        setError(customErr);
        return;
      }
      resolvedIndustry = customIndustry.trim();
    }
    setIndustryError(null);

    if (!isValidIsoCurrencyCode(currency)) {
      const message = "Please select a valid ISO 4217 budget currency.";
      setBudgetError(message);
      setError(message);
      return;
    }

    const parsedBudget = parseBudgetInput(budgetInput, currency);
    if (!parsedBudget.valid || parsedBudget.value === null) {
      const message = parsedBudget.error || "Please enter a valid positive budget.";
      setBudgetError(message);
      setError(message);
      return;
    }

    setBudgetError(null);
    setIsSubmitting(true);
    setError(null);

    try {
      const generatedTitle =
        formData.title.trim() ||
        formData.idea.split(" ").slice(0, 4).join(" ") + " AI";

      const payload: ProjectFormData = {
        ...formData,
        industry: resolvedIndustry,
        title: generatedTitle,
        budget: parsedBudget.value,
        budget_currency: currency,
      };

      const created = await createProjectApi(payload);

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
                <label
                  htmlFor="industry-select"
                  className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5"
                >
                  Industry / Sector <span className="text-rose-500">*</span>
                </label>
                <select
                  id="industry-select"
                  value={formData.industry}
                  onChange={(e) => handleIndustrySelect(e.target.value as PredefinedIndustryType)}
                  className="w-full px-3.5 py-2.5 rounded-xl text-sm border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
                >
                  {INDUSTRIES.map((ind) => (
                    <option key={ind} value={ind}>
                      {ind}
                    </option>
                  ))}
                </select>

                {isOtherIndustry && (
                  <div className="mt-3">
                    <label
                      htmlFor="custom-industry"
                      className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5"
                    >
                      Specify Your Industry <span className="text-rose-500">*</span>
                    </label>
                    <input
                      id="custom-industry"
                      name="customIndustry"
                      type="text"
                      required={isOtherIndustry}
                      maxLength={100}
                      placeholder="e.g. Real Estate / PropTech, LegalTech, FoodTech, SportsTech"
                      value={customIndustry}
                      onChange={(e) => handleCustomIndustryChange(e.target.value)}
                      onBlur={handleCustomIndustryBlur}
                      aria-invalid={Boolean(industryError)}
                      className={`w-full px-3.5 py-2.5 rounded-xl text-sm border bg-slate-50/50 dark:bg-slate-950/50 text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 ${industryError
                        ? "border-rose-400 dark:border-rose-700 focus:ring-rose-500/20 focus:border-rose-500"
                        : "border-slate-200 dark:border-slate-800 focus:ring-indigo-500/20 focus:border-indigo-500"
                        }`}
                    />
                    {industryError && (
                      <p className="mt-1.5 text-xs text-rose-600 dark:text-rose-400">
                        {industryError}
                      </p>
                    )}
                  </div>
                )}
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

            {/* Custom Estimated Budget with Searchable Multi-Currency Selector */}
            <div>
              <label
                htmlFor="estimated-budget"
                className="block text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300 mb-1.5"
              >
                Initial Estimated Budget ({selectedCurrencyMeta.code}) <span className="text-rose-500">*</span>
              </label>
              <div
                className={`flex items-stretch rounded-xl border bg-slate-50/50 dark:bg-slate-950/50 focus-within:ring-2 transition-colors ${budgetError
                  ? "border-rose-400 dark:border-rose-700 focus-within:ring-rose-500/20 focus-within:border-rose-500"
                  : "border-slate-200 dark:border-slate-800 focus-within:ring-indigo-500/20 focus-within:border-indigo-500"
                  }`}
              >
                <span
                  data-testid="budget-currency-symbol"
                  title={selectedCurrencyMeta.name}
                  className="inline-flex items-center justify-center min-w-[2.75rem] px-3 text-sm font-bold text-indigo-600 dark:text-indigo-400 border-r border-slate-200 dark:border-slate-800 bg-slate-100/70 dark:bg-slate-900/70 rounded-l-xl select-none"
                >
                  {selectedCurrencyMeta.symbol}
                </span>
                <input
                  id="estimated-budget"
                  name="budget"
                  type="text"
                  inputMode="decimal"
                  required
                  placeholder="Enter estimated budget"
                  value={budgetInput}
                  onChange={(e) => handleBudgetChange(e.target.value)}
                  onBlur={handleBudgetBlur}
                  aria-invalid={Boolean(budgetError)}
                  className="flex-1 min-w-0 px-3.5 py-2.5 bg-transparent text-sm text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none"
                />
                <CurrencySelector
                  value={currency}
                  disabled={isSubmitting}
                  onChange={(nextCode) => {
                    setCurrency(nextCode);
                    if (budgetError && budgetInput.trim()) {
                      const check = parseBudgetInput(budgetInput, nextCode);
                      if (check.valid) setBudgetError(null);
                    }
                  }}
                />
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
    <ProtectedRoute>
      <Suspense fallback={<div className="p-10 text-center text-sm text-slate-500">Loading form...</div>}>
        <NewProjectFormContent />
      </Suspense>
    </ProtectedRoute>
  );
}
