"""Helpers for parsing, validating, normalizing, and formatting multi-currency startup budgets."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
import math
import re
from typing import Any

DEFAULT_CURRENCY = "USD"

# Complete ISO 4217 active currency codes -> English display names
ISO_4217_CURRENCIES: dict[str, str] = {
    "AED": "United Arab Emirates Dirham",
    "AFN": "Afghan Afghani",
    "ALL": "Albanian Lek",
    "AMD": "Armenian Dram",
    "ANG": "Netherlands Antillean Guilder",
    "AOA": "Angolan Kwanza",
    "ARS": "Argentine Peso",
    "AUD": "Australian Dollar",
    "AWG": "Aruban Florin",
    "AZN": "Azerbaijani Manat",
    "BAM": "Bosnia-Herzegovina Convertible Mark",
    "BBD": "Barbadian Dollar",
    "BDT": "Bangladeshi Taka",
    "BGN": "Bulgarian Lev",
    "BHD": "Bahraini Dinar",
    "BIF": "Burundian Franc",
    "BMD": "Bermudan Dollar",
    "BND": "Brunei Dollar",
    "BOB": "Bolivian Boliviano",
    "BRL": "Brazilian Real",
    "BSD": "Bahamian Dollar",
    "BTN": "Bhutanese Ngultrum",
    "BWP": "Botswanan Pula",
    "BYN": "Belarusian Ruble",
    "BZD": "Belize Dollar",
    "CAD": "Canadian Dollar",
    "CDF": "Congolese Franc",
    "CHF": "Swiss Franc",
    "CLP": "Chilean Peso",
    "CNY": "Chinese Yuan",
    "COP": "Colombian Peso",
    "CRC": "Costa Rican Colón",
    "CUC": "Cuban Convertible Peso",
    "CUP": "Cuban Peso",
    "CVE": "Cape Verdean Escudo",
    "CZK": "Czech Koruna",
    "DJF": "Djiboutian Franc",
    "DKK": "Danish Krone",
    "DOP": "Dominican Peso",
    "DZD": "Algerian Dinar",
    "EGP": "Egyptian Pound",
    "ERN": "Eritrean Nakfa",
    "ETB": "Ethiopian Birr",
    "EUR": "Euro",
    "FJD": "Fijian Dollar",
    "FKP": "Falkland Islands Pound",
    "GBP": "British Pound",
    "GEL": "Georgian Lari",
    "GHS": "Ghanaian Cedi",
    "GIP": "Gibraltar Pound",
    "GMD": "Gambian Dalasi",
    "GNF": "Guinean Franc",
    "GTQ": "Guatemalan Quetzal",
    "GYD": "Guyanaese Dollar",
    "HKD": "Hong Kong Dollar",
    "HNL": "Honduran Lempira",
    "HRK": "Croatian Kuna",
    "HTG": "Haitian Gourde",
    "HUF": "Hungarian Forint",
    "IDR": "Indonesian Rupiah",
    "ILS": "Israeli New Shekel",
    "INR": "Indian Rupee",
    "IQD": "Iraqi Dinar",
    "IRR": "Iranian Rial",
    "ISK": "Icelandic Króna",
    "JMD": "Jamaican Dollar",
    "JOD": "Jordanian Dinar",
    "JPY": "Japanese Yen",
    "KES": "Kenyan Shilling",
    "KGS": "Kyrgyz Som",
    "KHR": "Cambodian Riel",
    "KMF": "Comorian Franc",
    "KPW": "North Korean Won",
    "KRW": "South Korean Won",
    "KWD": "Kuwaiti Dinar",
    "KYD": "Cayman Islands Dollar",
    "KZT": "Kazakhstani Tenge",
    "LAK": "Laotian Kip",
    "LBP": "Lebanese Pound",
    "LKR": "Sri Lankan Rupee",
    "LRD": "Liberian Dollar",
    "LSL": "Lesotho Loti",
    "LYD": "Libyan Dinar",
    "MAD": "Moroccan Dirham",
    "MDL": "Moldovan Leu",
    "MGA": "Malagasy Ariary",
    "MKD": "Macedonian Denar",
    "MMK": "Myanmar Kyat",
    "MNT": "Mongolian Tugrik",
    "MOP": "Macanese Pataca",
    "MRU": "Mauritanian Ouguiya",
    "MUR": "Mauritian Rupee",
    "MVR": "Maldivian Rufiyaa",
    "MWK": "Malawian Kwacha",
    "MXN": "Mexican Peso",
    "MYR": "Malaysian Ringgit",
    "MZN": "Mozambican Metical",
    "NAD": "Namibian Dollar",
    "NGN": "Nigerian Naira",
    "NIO": "Nicaraguan Córdoba",
    "NOK": "Norwegian Krone",
    "NPR": "Nepalese Rupee",
    "NZD": "New Zealand Dollar",
    "OMR": "Omani Rial",
    "PAB": "Panamanian Balboa",
    "PEN": "Peruvian Sol",
    "PGK": "Papua New Guinean Kina",
    "PHP": "Philippine Peso",
    "PKR": "Pakistani Rupee",
    "PLN": "Polish Zloty",
    "PYG": "Paraguayan Guarani",
    "QAR": "Qatari Riyal",
    "RON": "Romanian Leu",
    "RSD": "Serbian Dinar",
    "RUB": "Russian Ruble",
    "RWF": "Rwandan Franc",
    "SAR": "Saudi Riyal",
    "SBD": "Solomon Islands Dollar",
    "SCR": "Seychellois Rupee",
    "SDG": "Sudanese Pound",
    "SEK": "Swedish Krona",
    "SGD": "Singapore Dollar",
    "SHP": "St. Helena Pound",
    "SLE": "Sierra Leonean Leone",
    "SLL": "Sierra Leonean Leone (1964—2022)",
    "SOS": "Somali Shilling",
    "SRD": "Surinamese Dollar",
    "SSP": "South Sudanese Pound",
    "STN": "São Tomé & Príncipe Dobra",
    "SVC": "Salvadoran Colón",
    "SYP": "Syrian Pound",
    "SZL": "Swazi Lilangeni",
    "THB": "Thai Baht",
    "TJS": "Tajikistani Somoni",
    "TMT": "Turkmenistani Manat",
    "TND": "Tunisian Dinar",
    "TOP": "Tongan Paʻanga",
    "TRY": "Turkish Lira",
    "TTD": "Trinidad & Tobago Dollar",
    "TWD": "New Taiwan Dollar",
    "TZS": "Tanzanian Shilling",
    "UAH": "Ukrainian Hryvnia",
    "UGX": "Ugandan Shilling",
    "USD": "US Dollar",
    "UYU": "Uruguayan Peso",
    "UZS": "Uzbekistani Som",
    "VES": "Venezuelan Bolívar",
    "VND": "Vietnamese Dong",
    "VUV": "Vanuatu Vatu",
    "WST": "Samoan Tala",
    "XAF": "Central African CFA Franc",
    "XCD": "East Caribbean Dollar",
    "XCG": "Caribbean Guilder",
    "XDR": "Special Drawing Rights",
    "XOF": "West African CFA Franc",
    "XPF": "CFP Franc",
    "XSU": "Sucre",
    "YER": "Yemeni Rial",
    "ZAR": "South African Rand",
    "ZMW": "Zambian Kwacha",
    "ZWG": "Zimbabwean Gold",
    "ZWL": "Zimbabwean Dollar",
}

CURRENCY_SYMBOLS: dict[str, str] = {
    "USD": "$",
    "INR": "₹",
    "EUR": "€",
    "GBP": "£",
    "KRW": "₩",
    "CNY": "¥",
    "JPY": "¥",
    "CAD": "C$",
    "AUD": "A$",
    "SGD": "S$",
    "NZD": "NZ$",
    "HKD": "HK$",
    "TWD": "NT$",
    "BRL": "R$",
    "MXN": "MX$",
    "IDR": "Rp",
    "CHF": "CHF",
    "AED": "AED",
    "SAR": "SAR",
    "ZAR": "R",
    "THB": "฿",
    "PHP": "₱",
    "VND": "₫",
    "TRY": "₺",
    "ILS": "₪",
    "NGN": "₦",
    "RUB": "₽",
    "UAH": "₴",
    "PLN": "zł",
    "SEK": "kr",
    "NOK": "kr",
    "DKK": "kr",
    "MYR": "RM",
    "PKR": "Rs",
    "BDT": "৳",
    "NPR": "Rs",
    "LKR": "Rs",
    "EGP": "E£",
    "KES": "KSh",
}

ZERO_DECIMAL_CURRENCIES = frozenset(
    {"BIF", "CLP", "DJF", "GNF", "ISK", "JPY", "KMF", "KRW", "PYG", "RWF", "UGX", "VND", "VUV", "XAF", "XOF", "XPF"}
)

# Common currency prefixes/symbols allowed when parsing user-typed numeric strings
_SYMBOL_PREFIX_PATTERN = re.compile(
    r"^\s*(?:US\$|CA\$|C\$|A\$|S\$|NZ\$|HK\$|NT\$|MX\$|R\$|Rp|Rs\.?|CHF|AED|SAR|[\$₹€£₩¥₺₪₦₫₱₽₴฿])\s*",
    re.IGNORECASE,
)
_CODE_SUFFIX_PATTERN = re.compile(r"\s*([A-Za-z]{3})\s*$")
_PURE_DECIMAL_PATTERN = re.compile(r"^[+-]?(?:\d+(?:,\d{2,3})*|\d+)(?:\.\d+)?$|^[+-]?\d+(?:\.\d+)?$")


def normalize_currency_code(
    raw: Any,
    *,
    default: str | None = DEFAULT_CURRENCY,
) -> str:
    """Validate and normalize an ISO 4217 currency code to uppercase."""
    if raw is None:
        if default is not None:
            return default
        raise ValueError("Currency code is required.")

    if isinstance(raw, bool) or not isinstance(raw, str):
        raise ValueError("Currency code must be a valid 3-letter ISO 4217 code (e.g. USD, INR, EUR).")

    cleaned = raw.strip().upper()
    if not cleaned:
        raise ValueError("Currency code must not be empty.")

    if cleaned not in ISO_4217_CURRENCIES:
        raise ValueError(
            f"Invalid ISO 4217 currency code '{cleaned}'. Please select a valid currency such as USD, INR, EUR, GBP, or KRW."
        )
    return cleaned


def get_currency_symbol(currency: str | None) -> str:
    """Return the display symbol for a validated currency code."""
    code = normalize_currency_code(currency, default=DEFAULT_CURRENCY)
    return CURRENCY_SYMBOLS.get(code, code)


def get_currency_name(currency: str | None) -> str:
    """Return the English currency name for a validated currency code."""
    code = normalize_currency_code(currency, default=DEFAULT_CURRENCY)
    return ISO_4217_CURRENCIES.get(code, code)


def _format_decimal_clean(value: Decimal) -> str:
    """Render a positive Decimal without scientific notation or redundant trailing zeros."""
    normalized = value.normalize()
    text = format(normalized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def _strip_budget_decorations(raw: str, currency: str = DEFAULT_CURRENCY) -> str:
    """Strip recognized leading currency symbol and optional trailing currency code."""
    text = raw.strip()
    text = _SYMBOL_PREFIX_PATTERN.sub("", text, count=1).strip()

    code_match = _CODE_SUFFIX_PATTERN.search(text)
    if code_match:
        trailing = code_match.group(1).upper()
        if trailing == currency or trailing in ISO_4217_CURRENCIES:
            text = text[: code_match.start()].strip()

    return text


def _format_indian_integer(int_str: str) -> str:
    """Format a non-negative integer digit string using Indian numbering (xx,xx,xxx)."""
    if len(int_str) <= 3:
        return int_str
    last_three = int_str[-3:]
    rest = int_str[:-3]
    groups: list[str] = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    groups.reverse()
    return f"{','.join(groups)},{last_three}"


def format_locale_number(amount: float, currency: str = DEFAULT_CURRENCY) -> str:
    """Format a numeric amount according to currency conventions (e.g. 10,00,000 for INR)."""
    code = normalize_currency_code(currency, default=DEFAULT_CURRENCY)
    is_whole = float(amount).is_integer()

    if code in ZERO_DECIMAL_CURRENCIES and is_whole:
        decimals = 0
    elif is_whole:
        decimals = 0
    else:
        decimals = 2

    if code == "INR":
        rounded = f"{amount:.{decimals}f}"
        if "." in rounded:
            int_part, frac_part = rounded.split(".", 1)
            return f"{_format_indian_integer(int_part)}.{frac_part}"
        return _format_indian_integer(rounded)

    if decimals == 0:
        return f"{int(round(amount)):,}"
    return f"{amount:,.2f}"


def parse_budget_value(
    raw: int | float | str | None,
    currency: str = DEFAULT_CURRENCY,
) -> tuple[str, float | None]:
    """Validate and normalize a budget input into (storage_string, numeric_amount).

    - Positive numbers (int/float) and formatted numeric strings like "$5,000",
      "₹10,00,000", "50,000 EUR", or "75500.50" are normalized cleanly.
    - Zero, negative, NaN/Inf, or blank inputs raise ValueError.
    - Non-numeric legacy range strings (e.g. "$50,000 - $250,000 (Seed Funded)")
      are preserved as-is with numeric_amount=None for backwards compatibility.
    """
    code = normalize_currency_code(currency, default=DEFAULT_CURRENCY)

    if raw is None:
        return "10000", 10000.0

    if isinstance(raw, bool):
        raise ValueError("Budget must be a positive numeric amount.")

    if isinstance(raw, (int, float)):
        numeric = float(raw)
        if not math.isfinite(numeric) or numeric <= 0:
            raise ValueError("Budget must be a positive amount greater than zero.")
        dec = Decimal(str(raw))
        return _format_decimal_clean(dec), numeric

    if isinstance(raw, str):
        stripped = raw.strip()
        if not stripped:
            raise ValueError("Budget is required and must be greater than zero.")

        candidate = _strip_budget_decorations(stripped, currency=code)
        if candidate and _PURE_DECIMAL_PATTERN.match(candidate):
            cleaned = candidate.replace(",", "")
            try:
                dec = Decimal(cleaned)
            except InvalidOperation as exc:
                raise ValueError("Budget must be a valid numeric amount.") from exc
            if not dec.is_finite() or dec <= 0:
                raise ValueError("Budget must be greater than zero.")
            return _format_decimal_clean(dec), float(dec)

        # Preserve historical/range strings (e.g. "$100k - $250k") when sent by legacy callers
        return stripped, None

    raise ValueError("Budget must be a positive numeric amount.")


def extract_numeric_budget(
    budget: int | float | str | None,
    budget_amount: float | None = None,
    budget_currency: str | None = DEFAULT_CURRENCY,
) -> float | None:
    """Return a positive float budget if one can be extracted, else None."""
    if budget_amount is not None and not isinstance(budget_amount, bool):
        try:
            amt = float(budget_amount)
            if math.isfinite(amt) and amt > 0:
                return amt
        except (TypeError, ValueError):
            pass

    if budget is None or isinstance(budget, bool):
        return None
    if isinstance(budget, (int, float)):
        val = float(budget)
        return val if math.isfinite(val) and val > 0 else None
    if isinstance(budget, str):
        code = normalize_currency_code(budget_currency, default=DEFAULT_CURRENCY)
        candidate = _strip_budget_decorations(budget, currency=code)
        if candidate and _PURE_DECIMAL_PATTERN.match(candidate):
            try:
                val = float(candidate.replace(",", ""))
                return val if math.isfinite(val) and val > 0 else None
            except ValueError:
                return None
    return None


def format_currency_amount(
    amount: float,
    currency: str | None = DEFAULT_CURRENCY,
    *,
    include_code: bool = False,
) -> str:
    """Format a positive numeric amount using proper symbol and locale grouping."""
    code = normalize_currency_code(currency, default=DEFAULT_CURRENCY)
    symbol = get_currency_symbol(code)
    formatted_number = format_locale_number(amount, code)

    if symbol == code or (len(symbol) >= 2 and symbol.isalpha()):
        rendered = f"{symbol} {formatted_number}"
        if include_code and symbol != code:
            return f"{rendered} {code}"
        return rendered

    rendered = f"{symbol}{formatted_number}"
    if include_code:
        return f"{rendered} {code}"
    return rendered


def _is_range_or_label_budget(budget: Any, currency: str) -> bool:
    """Return True when budget is a human-formatted range/label string rather than a single number."""
    if not isinstance(budget, str):
        return False
    stripped = budget.strip()
    if not stripped:
        return False
    candidate = _strip_budget_decorations(stripped, currency=currency)
    return not bool(candidate and _PURE_DECIMAL_PATTERN.match(candidate))


def format_budget_display(
    budget: int | float | str | None,
    budget_amount: float | None = None,
    budget_currency: str | None = DEFAULT_CURRENCY,
) -> str:
    """Format a project budget cleanly for UI and PDF display using locale currency formatting."""
    code = normalize_currency_code(budget_currency, default=DEFAULT_CURRENCY)
    if _is_range_or_label_budget(budget, code):
        return str(budget).strip()
    numeric = extract_numeric_budget(budget, budget_amount, code)
    if numeric is not None:
        return format_currency_amount(numeric, code, include_code=False)
    if isinstance(budget, str) and budget.strip():
        return budget.strip()
    return "Unspecified initial budget"


def format_budget_with_currency(
    budget: int | float | str | None,
    budget_amount: float | None = None,
    budget_currency: str | None = DEFAULT_CURRENCY,
) -> str:
    """Format a project budget with both locale symbol and ISO code for LLM clarity."""
    code = normalize_currency_code(budget_currency, default=DEFAULT_CURRENCY)
    if _is_range_or_label_budget(budget, code):
        text = str(budget).strip()
        return text if code in text.upper() else f"{text} ({code})"
    numeric = extract_numeric_budget(budget, budget_amount, code)
    if numeric is not None:
        return format_currency_amount(numeric, code, include_code=True)
    if isinstance(budget, str) and budget.strip():
        return budget.strip()
    return f"Unspecified initial budget ({code})"


def format_budget_usd(
    budget: int | float | str | None,
    budget_amount: float | None = None,
    budget_currency: str | None = DEFAULT_CURRENCY,
) -> str:
    """Backwards-compatible prompt formatter; preserves exact USD formatting and supports ISO currencies."""
    return format_budget_with_currency(budget, budget_amount, budget_currency)


def build_budget_constraint_guidance(
    budget: int | float | str | None,
    budget_amount: float | None = None,
    budget_currency: str | None = DEFAULT_CURRENCY,
) -> str:
    """Return concrete planning guidance scaled strictly to the user's exact budget and currency."""
    code = normalize_currency_code(budget_currency, default=DEFAULT_CURRENCY)
    currency_name = get_currency_name(code)
    symbol = get_currency_symbol(code)
    numeric = extract_numeric_budget(budget, budget_amount, code)

    if numeric is None:
        return (
            f"Align all scope, tooling, burn rate, and hiring assumptions strictly with "
            f"the stated capital budget ({format_budget_with_currency(budget, budget_amount, code)}) "
            f"using currency {code} ({symbol}) consistently without silently converting to another currency."
        )

    formatted = format_budget_with_currency(budget, numeric, code)
    currency_rule = (
        f" Express all budgets, pricing, costs, and projections in {code} ({currency_name}, {symbol}) "
        f"without automatically converting the budget into USD."
    )

    if code == "USD":
        if numeric < 10_000:
            return (
                f"STRICT ULTRA-LEAN CONSTRAINT ({formatted}): Design for a solo/micro-team using "
                f"low-cost serverless/managed tiers, open-source tooling, organic/community GTM, "
                f"and monthly burn proportional to {formatted} (avoid oversized hires or expensive paid ads)."
                f"{currency_rule}"
            )
        if numeric < 50_000:
            return (
                f"LEAN PRE-SEED CONSTRAINT ({formatted}): Prioritize a focused MVP, selective "
                f"contractor/cloud spend, low-CAC acquisition channels, and a monthly burn rate "
                f"that preserves runway within {formatted}.{currency_rule}"
            )
        if numeric < 250_000:
            return (
                f"SEED-STAGE BUDGET ({formatted}): Balance core engineering velocity, scalable "
                f"cloud infrastructure, targeted GTM experiments, and realistic 12-month burn within {formatted}."
                f"{currency_rule}"
            )
        return (
            f"VENTURE / GROWTH BUDGET ({formatted}): Support multi-role execution, resilient "
            f"production architecture, multi-channel customer acquisition, and scaled unit economics "
            f"calibrated to {formatted}.{currency_rule}"
        )

    return (
        f"MULTI-CURRENCY CAPITAL CONSTRAINT ({formatted}): Treat {formatted} ({currency_name}) "
        f"as the direct source of truth. Do NOT automatically convert {code} into USD or mix currencies. "
        f"Calibrate hiring, infrastructure spend, GTM acquisition budget, monthly burn rate, revenue projections, "
        f"and runway realistically to local operating economics for {formatted}."
    )


def extract_budget_prompt_context(
    project_info: dict[str, Any],
    *,
    budget_override: int | float | str | None = None,
    currency_override: str | None = None,
) -> dict[str, Any]:
    """Extract normalized budget and currency context shared by all AI agent prompts."""
    raw_currency = (
        currency_override
        if currency_override is not None
        else (
            project_info.get("budget_currency")
            or project_info.get("budgetCurrency")
            or project_info.get("currency")
            or DEFAULT_CURRENCY
        )
    )
    code = normalize_currency_code(raw_currency, default=DEFAULT_CURRENCY)
    raw_budget = budget_override if budget_override is not None else project_info.get("budget")
    raw_amount = project_info.get("budget_amount")
    if raw_amount is None:
        raw_amount = project_info.get("budgetAmount")
    numeric_budget = extract_numeric_budget(raw_budget, raw_amount, code)
    return {
        "currency": code,
        "currency_name": get_currency_name(code),
        "currency_symbol": get_currency_symbol(code),
        "numeric_budget": numeric_budget,
        "numeric_formatted": format_locale_number(numeric_budget, code) if numeric_budget is not None else None,
        "display_budget": format_budget_display(raw_budget, numeric_budget, code),
        "formatted_budget": format_budget_with_currency(raw_budget, numeric_budget, code),
        "guidance": build_budget_constraint_guidance(raw_budget, numeric_budget, code),
    }
