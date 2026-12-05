import { DEFAULT_CURRENCY, getCurrencyMeta } from "./currencies";

const PURE_NUMBER_PATTERN = /^[+-]?(?:\d+\.?\d*|\.\d+)$/;

export interface ParsedBudgetResult {
  valid: boolean;
  value: number | null;
  error?: string;
}

/**
 * Parses a user-entered budget string (supporting optional currency symbols,
 * commas, and trailing currency codes) and validates a positive finite number.
 */
export function parseBudgetInput(
  raw: string,
  currencyCode: string = DEFAULT_CURRENCY
): ParsedBudgetResult {
  const trimmed = raw.trim();
  if (!trimmed) {
    return {
      valid: false,
      value: null,
      error: "Estimated budget is required.",
    };
  }

  const meta = getCurrencyMeta(currencyCode);
  let normalized = trimmed
    .replace(/^(?:US\$|CA\$|C\$|A\$|S\$|NZ\$|HK\$|NT\$|MX\$|R\$|Rp|Rs\.?|[$₹€£₩¥₺₪₦₫₱₽₴฿])\s*/i, "")
    .replace(/,/g, "")
    .trim();

  if (meta.symbol && normalized.toLowerCase().startsWith(meta.symbol.toLowerCase())) {
    normalized = normalized.slice(meta.symbol.length).trim();
  }

  const trailingCodeMatch = normalized.match(/\s*([a-zA-Z]{3})$/);
  if (trailingCodeMatch) {
    normalized = normalized.slice(0, normalized.length - trailingCodeMatch[0].length).trim();
  }

  if (!PURE_NUMBER_PATTERN.test(normalized)) {
    return {
      valid: false,
      value: null,
      error: "Please enter a valid numeric budget amount (e.g. 25000 or 1000000).",
    };
  }

  const numeric = Number(normalized);
  if (!Number.isFinite(numeric) || numeric <= 0) {
    return {
      valid: false,
      value: null,
      error: "Estimated budget must be greater than zero.",
    };
  }

  return { valid: true, value: numeric };
}

/**
 * Formats a positive numeric amount with locale-appropriate grouping and currency symbol
 * (e.g. INR -> "₹10,00,000", USD -> "$25,000", EUR -> "€25,000", KRW -> "₩50,000,000", CNY -> "¥100,000").
 */
export function formatCurrencyAmount(
  amount: number,
  currencyCode: string = DEFAULT_CURRENCY
): string {
  const meta = getCurrencyMeta(currencyCode);
  const isWhole = Number.isInteger(amount);
  const maxDecimals = meta.decimals === 0 && isWhole ? 0 : isWhole ? 0 : 2;

  const formattedNumber = new Intl.NumberFormat(meta.locale, {
    minimumFractionDigits: maxDecimals,
    maximumFractionDigits: maxDecimals,
  }).format(amount);

  if (meta.symbol === meta.code || (meta.symbol.length >= 2 && /^[A-Za-z]+$/.test(meta.symbol))) {
    return `${meta.symbol} ${formattedNumber}`;
  }

  return `${meta.symbol}${formattedNumber}`;
}

/**
 * Formats numeric budgets using proper locale currency formatting
 * while preserving historical range strings on legacy/demo projects.
 */
export function formatBudgetDisplay(
  budget: string | number | null | undefined,
  budgetAmount?: number | null,
  budgetCurrency: string = DEFAULT_CURRENCY
): string {
  const currency = (budgetCurrency || DEFAULT_CURRENCY).trim().toUpperCase();

  if (typeof budget === "string") {
    const trimmed = budget.trim();
    if (trimmed) {
      const parsed = parseBudgetInput(trimmed, currency);
      if (!parsed.valid) {
        return trimmed;
      }
    }
  }

  if (typeof budgetAmount === "number" && Number.isFinite(budgetAmount) && budgetAmount > 0) {
    return formatCurrencyAmount(budgetAmount, currency);
  }

  if (typeof budget === "number" && Number.isFinite(budget) && budget > 0) {
    return formatCurrencyAmount(budget, currency);
  }

  if (typeof budget === "string") {
    const trimmed = budget.trim();
    if (!trimmed) return "Unspecified";

    const parsed = parseBudgetInput(trimmed, currency);
    if (parsed.valid && parsed.value !== null) {
      return formatCurrencyAmount(parsed.value, currency);
    }
    return trimmed;
  }

  return "Unspecified";
}
