"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import { Check, ChevronDown, Search, X } from "lucide-react";
import {
  CurrencyMeta,
  filterCurrencies,
  getCurrencyMeta,
} from "@/lib/currencies";

interface CurrencySelectorProps {
  value: string;
  onChange: (code: string) => void;
  disabled?: boolean;
}

export function CurrencySelector({
  value,
  onChange,
  disabled = false,
}: CurrencySelectorProps) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const containerRef = useRef<HTMLDivElement>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);

  const selectedMeta = useMemo(() => getCurrencyMeta(value), [value]);
  const filtered = useMemo(() => filterCurrencies(query), [query]);

  useEffect(() => {
    if (!open) return;

    const timer = setTimeout(() => {
      searchInputRef.current?.focus();
    }, 10);

    const handleClickOutside = (event: MouseEvent) => {
      if (
        containerRef.current &&
        !containerRef.current.contains(event.target as Node)
      ) {
        setOpen(false);
      }
    };

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      clearTimeout(timer);
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [open]);

  const handleSelect = (currency: CurrencyMeta) => {
    onChange(currency.code);
    setOpen(false);
    setQuery("");
  };

  return (
    <div ref={containerRef} className="relative flex-shrink-0">
      <button
        type="button"
        disabled={disabled}
        onClick={() => setOpen((prev) => !prev)}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={`Select budget currency (currently ${selectedMeta.code} - ${selectedMeta.name})`}
        data-testid="currency-selector-trigger"
        className="h-full inline-flex items-center gap-1.5 px-3.5 py-2.5 text-xs font-bold tracking-wider rounded-r-xl border-l border-slate-200 dark:border-slate-800 bg-slate-100/80 dark:bg-slate-900 text-slate-700 dark:text-slate-200 hover:bg-slate-200/70 dark:hover:bg-slate-800 transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500/30 disabled:opacity-50"
      >
        <span>{selectedMeta.code}</span>
        <ChevronDown
          className={`w-3.5 h-3.5 text-slate-500 transition-transform ${
            open ? "rotate-180" : ""
          }`}
        />
      </button>

      {open && (
        <div
          className="absolute right-0 mt-2 w-80 max-w-[calc(100vw-2rem)] rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-2xl z-50 overflow-hidden"
          role="dialog"
          aria-label="Currency selection"
        >
          {/* Search Input */}
          <div className="p-2.5 border-b border-slate-100 dark:border-slate-800">
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                ref={searchInputRef}
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search name, code, or symbol (INR, ₹, Euro)..."
                aria-label="Search currencies"
                data-testid="currency-search-input"
                className="w-full pl-8 pr-7 py-2 rounded-lg text-xs border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
              />
              {query && (
                <button
                  type="button"
                  onClick={() => setQuery("")}
                  aria-label="Clear currency search"
                  className="absolute right-2 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
                >
                  <X className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          </div>

          {/* Options List */}
          <ul
            role="listbox"
            aria-label="Available currencies"
            className="max-h-64 overflow-y-auto py-1 divide-y divide-slate-50 dark:divide-slate-800/50"
          >
            {filtered.length === 0 ? (
              <li className="px-4 py-6 text-center text-xs text-slate-500 dark:text-slate-400">
                No currencies match &ldquo;{query}&rdquo;.
              </li>
            ) : (
              filtered.map((currency) => {
                const isSelected = currency.code === selectedMeta.code;
                return (
                  <li key={currency.code} role="option" aria-selected={isSelected}>
                    <button
                      type="button"
                      onClick={() => handleSelect(currency)}
                      data-testid={`currency-option-${currency.code}`}
                      className={`w-full flex items-center justify-between gap-2 px-3 py-2 text-left text-xs transition-colors ${
                        isSelected
                          ? "bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 font-semibold"
                          : "text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800/70"
                      }`}
                    >
                      <div className="flex items-center gap-2.5 min-w-0">
                        <span className="inline-flex items-center justify-center min-w-[2.25rem] px-1.5 py-0.5 rounded-md bg-slate-100 dark:bg-slate-800 text-[11px] font-bold text-slate-800 dark:text-slate-200">
                          {currency.symbol}
                        </span>
                        <span className="font-mono font-bold text-slate-900 dark:text-white">
                          {currency.code}
                        </span>
                        <span className="text-slate-500 dark:text-slate-400 truncate">
                          {currency.name}
                        </span>
                      </div>
                      {isSelected && (
                        <Check className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400 flex-shrink-0" />
                      )}
                    </button>
                  </li>
                );
              })
            )}
          </ul>
        </div>
      )}
    </div>
  );
}
