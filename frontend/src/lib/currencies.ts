export interface CurrencyMeta {
  code: string;
  name: string;
  symbol: string;
  locale: string;
  decimals?: number;
}

export const DEFAULT_CURRENCY = "USD";

/**
 * Curated metadata for commonly used international currencies ensuring accurate
 * symbols, display names, and locale grouping across browsers.
 */
export const FEATURED_CURRENCIES: CurrencyMeta[] = [
  { code: "USD", name: "US Dollar", symbol: "$", locale: "en-US" },
  { code: "INR", name: "Indian Rupee", symbol: "₹", locale: "en-IN" },
  { code: "EUR", name: "Euro", symbol: "€", locale: "en-IE" },
  { code: "GBP", name: "British Pound", symbol: "£", locale: "en-GB" },
  { code: "KRW", name: "South Korean Won", symbol: "₩", locale: "ko-KR", decimals: 0 },
  { code: "CNY", name: "Chinese Yuan", symbol: "¥", locale: "en-US" },
  { code: "JPY", name: "Japanese Yen", symbol: "¥", locale: "ja-JP", decimals: 0 },
  { code: "CAD", name: "Canadian Dollar", symbol: "C$", locale: "en-US" },
  { code: "AUD", name: "Australian Dollar", symbol: "A$", locale: "en-US" },
  { code: "SGD", name: "Singapore Dollar", symbol: "S$", locale: "en-US" },
  { code: "AED", name: "UAE Dirham", symbol: "AED", locale: "en-US" },
  { code: "CHF", name: "Swiss Franc", symbol: "CHF", locale: "en-US" },
  { code: "SAR", name: "Saudi Riyal", symbol: "SAR", locale: "en-US" },
  { code: "BRL", name: "Brazilian Real", symbol: "R$", locale: "en-US" },
  { code: "IDR", name: "Indonesian Rupiah", symbol: "Rp", locale: "en-US" },
];

const EXTRA_SYMBOL_OVERRIDES: Record<string, { symbol: string; locale?: string; decimals?: number }> = {
  NZD: { symbol: "NZ$", locale: "en-US" },
  HKD: { symbol: "HK$", locale: "en-US" },
  TWD: { symbol: "NT$", locale: "en-US" },
  MXN: { symbol: "MX$", locale: "en-US" },
  ZAR: { symbol: "R", locale: "en-US" },
  THB: { symbol: "฿", locale: "en-US" },
  PHP: { symbol: "₱", locale: "en-US" },
  VND: { symbol: "₫", locale: "en-US", decimals: 0 },
  TRY: { symbol: "₺", locale: "en-US" },
  ILS: { symbol: "₪", locale: "en-US" },
  NGN: { symbol: "₦", locale: "en-US" },
  RUB: { symbol: "₽", locale: "en-US" },
  UAH: { symbol: "₴", locale: "en-US" },
  PLN: { symbol: "zł", locale: "en-US" },
  SEK: { symbol: "kr", locale: "en-US" },
  NOK: { symbol: "kr", locale: "en-US" },
  DKK: { symbol: "kr", locale: "en-US" },
  MYR: { symbol: "RM", locale: "en-US" },
  PKR: { symbol: "Rs", locale: "en-US" },
  BDT: { symbol: "৳", locale: "en-US" },
  NPR: { symbol: "Rs", locale: "en-US" },
  LKR: { symbol: "Rs", locale: "en-US" },
  EGP: { symbol: "E£", locale: "en-US" },
  KES: { symbol: "KSh", locale: "en-US" },
};

const FALLBACK_ISO_4217_CODES: string[] = [
  "AED", "AFN", "ALL", "AMD", "ANG", "AOA", "ARS", "AUD", "AWG", "AZN",
  "BAM", "BBD", "BDT", "BGN", "BHD", "BIF", "BMD", "BND", "BOB", "BRL",
  "BSD", "BTN", "BWP", "BYN", "BZD", "CAD", "CDF", "CHF", "CLP", "CNY",
  "COP", "CRC", "CUP", "CVE", "CZK", "DJF", "DKK", "DOP", "DZD", "EGP",
  "ERN", "ETB", "EUR", "FJD", "FKP", "GBP", "GEL", "GHS", "GIP", "GMD",
  "GNF", "GTQ", "GYD", "HKD", "HNL", "HTG", "HUF", "IDR", "ILS", "INR",
  "IQD", "IRR", "ISK", "JMD", "JOD", "JPY", "KES", "KGS", "KHR", "KMF",
  "KPW", "KRW", "KWD", "KYD", "KZT", "LAK", "LBP", "LKR", "LRD", "LSL",
  "LYD", "MAD", "MDL", "MGA", "MKD", "MMK", "MNT", "MOP", "MRU", "MUR",
  "MVR", "MWK", "MXN", "MYR", "MZN", "NAD", "NGN", "NIO", "NOK", "NPR",
  "NZD", "OMR", "PAB", "PEN", "PGK", "PHP", "PKR", "PLN", "PYG", "QAR",
  "RON", "RSD", "RUB", "RWF", "SAR", "SBD", "SCR", "SDG", "SEK", "SGD",
  "SHP", "SLE", "SOS", "SRD", "SSP", "STN", "SYP", "SZL", "THB", "TJS",
  "TMT", "TND", "TOP", "TRY", "TTD", "TWD", "TZS", "UAH", "UGX", "USD",
  "UYU", "UZS", "VES", "VND", "VUV", "WST", "XAF", "XCD", "XOF", "XPF",
  "YER", "ZAR", "ZMW", "ZWG", "ZWL",
];

function resolveCurrencySymbolFromIntl(code: string): string {
  const override = EXTRA_SYMBOL_OVERRIDES[code];
  if (override) return override.symbol;

  try {
    const parts = new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: code,
      currencyDisplay: "narrowSymbol",
    }).formatToParts(0);
    const symbolPart = parts.find((p) => p.type === "currency")?.value;
    if (symbolPart && symbolPart.trim()) {
      return symbolPart.trim();
    }
  } catch {
    // Fall back to ISO code
  }
  return code;
}

function buildCurrencyCatalog(): CurrencyMeta[] {
  const featuredMap = new Map<string, CurrencyMeta>(
    FEATURED_CURRENCIES.map((item) => [item.code, item])
  );

  let isoCodes: string[] = FALLBACK_ISO_4217_CODES;
  const intlWithSupported = Intl as unknown as {
    supportedValuesOf?: (key: string) => string[];
  };
  if (typeof intlWithSupported.supportedValuesOf === "function") {
    try {
      const supported = intlWithSupported.supportedValuesOf("currency");
      if (Array.isArray(supported) && supported.length > 0) {
        isoCodes = supported;
      }
    } catch {
      // Keep fallback ISO list
    }
  }

  let displayNames: Intl.DisplayNames | null = null;
  if (typeof Intl.DisplayNames === "function") {
    try {
      displayNames = new Intl.DisplayNames(["en"], { type: "currency" });
    } catch {
      displayNames = null;
    }
  }

  const featuredOrder = FEATURED_CURRENCIES.map((c) => c.code);
  const additionalCodes = isoCodes
    .map((c) => c.toUpperCase())
    .filter((code) => !featuredMap.has(code))
    .sort((a, b) => a.localeCompare(b));

  const catalog: CurrencyMeta[] = [];

  for (const code of featuredOrder) {
    const meta = featuredMap.get(code);
    if (meta) catalog.push(meta);
  }

  for (const code of additionalCodes) {
    const override = EXTRA_SYMBOL_OVERRIDES[code];
    const resolvedName = displayNames?.of(code) || code;
    catalog.push({
      code,
      name: resolvedName,
      symbol: resolveCurrencySymbolFromIntl(code),
      locale: override?.locale || "en-US",
      decimals: override?.decimals,
    });
  }

  return catalog;
}

export const ALL_CURRENCIES: CurrencyMeta[] = buildCurrencyCatalog();

const CURRENCY_BY_CODE = new Map<string, CurrencyMeta>(
  ALL_CURRENCIES.map((c) => [c.code, c])
);

export function isValidIsoCurrencyCode(code: string | null | undefined): boolean {
  if (!code) return false;
  return CURRENCY_BY_CODE.has(code.trim().toUpperCase());
}

export function getCurrencyMeta(code: string | null | undefined): CurrencyMeta {
  const normalized = (code || DEFAULT_CURRENCY).trim().toUpperCase();
  return (
    CURRENCY_BY_CODE.get(normalized) || {
      code: normalized || DEFAULT_CURRENCY,
      name: normalized || "US Dollar",
      symbol: normalized || "$",
      locale: "en-US",
    }
  );
}

export function filterCurrencies(query: string): CurrencyMeta[] {
  const trimmed = query.trim().toLowerCase();
  if (!trimmed) return ALL_CURRENCIES;

  return ALL_CURRENCIES.filter(
    (c) =>
      c.code.toLowerCase().includes(trimmed) ||
      c.name.toLowerCase().includes(trimmed) ||
      c.symbol.toLowerCase().includes(trimmed)
  );
}
