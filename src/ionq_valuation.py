"""
================================================================================
 IONQ (IONQ): COMPLETE STOCK VALUATION MODEL
 Designed for Google Colab | Equity-research style | Beginner friendly
================================================================================

 HOW TO USE IN GOOGLE COLAB
 --------------------------
 1. Go to https://colab.research.google.com  ->  File -> New notebook
 2. Paste this ENTIRE script into one cell and press Shift+Enter.
    (Or split it into cells at each "SECTION" banner for a notebook feel.)

 WHAT THIS MODEL DOES
 --------------------
 1. Pulls IonQ's live financial statements & market data from Yahoo Finance
 2. Computes and grades 11 key performance indicators (KPIs)
 3. Builds a 5-year Discounted Cash Flow (DCF) valuation
 4. Compares IonQ to public quantum-computing peers (relative valuation)
 5. Runs a WACC x terminal-growth sensitivity analysis
 6. Draws 7 professional charts
 7. Generates a bull / base / bear investment summary and a final rating

 CONFIGURED STANCE: OPTIMISTIC (BULL CASE)
 -----------------------------------------
 This copy ships with deliberately optimistic assumptions in SECTION 1
 (labeled there, with neutral baseline values in [brackets]). I label
 the stance because optimism about quantum computing drove this project,
 and the assumptions reflect that view.

 IMPORTANT CONTEXT FOR IONQ
 --------------------------
 IonQ is a pre-profitability, hyper-growth quantum computing company.
 Revenue is small, margins sit far below zero, and the company burns cash.
 A DCF for a company like this swings hard on small assumption
 changes, so treat the output as a way to reason about what the price
 implies rather than a precise value.

 DISCLAIMER: Educational tool only. Not investment advice.
================================================================================
"""

# ==============================================================================
# SECTION 0: PACKAGE INSTALLATION
# ------------------------------------------------------------------------------
# Google Colab ships with pandas / numpy / matplotlib / scipy / seaborn.
# yfinance and tabulate usually need installing. This block installs anything
# missing so the script runs without setup steps.
# ==============================================================================
import importlib
import subprocess
import sys

for _pkg, _import_name in [("yfinance", "yfinance"),
                           ("tabulate", "tabulate"),
                           ("seaborn", "seaborn")]:
    try:
        importlib.import_module(_import_name)
    except ImportError:
        print(f"Installing {_pkg} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", _pkg])

import warnings
warnings.filterwarnings("ignore")          # keep notebook output clean

import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from tabulate import tabulate

sns.set_theme(style="whitegrid")           # consistent, clean chart styling
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

# ==============================================================================
# SECTION 1: USER ASSUMPTIONS
# ------------------------------------------------------------------------------
# >>> STANCE: OPTIMISTIC / BULL-CASE CONFIGURATION <<<
#
# These assumptions deliberately encode a BELIEVER'S view of IonQ:
# commercial quantum advantage arrives roughly on schedule, IonQ executes,
# and the market rewards it with premium multiples. This is disclosed
# up front so a reader knows which scenario this file encodes.
# A neutral baseline is shown in [brackets] next to each optimistic value
# for comparison.
#
# Every input that drives the valuation lives here, one variable each.
# ==============================================================================

TICKER = "IONQ"

# ---- Revenue growth, Years 1-5 (decimal: 0.90 = +90% vs prior year) ----------
# Optimistic view: IonQ guided to >100% ORGANIC growth for 2026 and raised
# full-year guidance to $260-270M, with $470M of contracted backlog (RPO)
# giving multi-year visibility. We assume hyper-growth persists, fading
# only gradually as the base compounds.            [neutral: .80/.65/.55/.45/.35]
REVENUE_GROWTH_Y1 = 0.90
REVENUE_GROWTH_Y2 = 0.75
REVENUE_GROWTH_Y3 = 0.60
REVENUE_GROWTH_Y4 = 0.50
REVENUE_GROWTH_Y5 = 0.40

# ---- Terminal (perpetual) growth rate ----------------------------------------
# Growth assumed FOREVER after Year 5. Must be < WACC. Held at 3% even in
# the bull case: a perpetual rate above long-run nominal GDP (~4-5%) would
# imply the company eventually outgrows the economy itself, so standard
# practice caps terminal growth at GDP+inflation regardless of stance.
#                                                                [neutral: 0.03]
TERMINAL_GROWTH = 0.03

# ---- Discount rate (WACC) ----------------------------------------------------
# Optimistic view: as IonQ scales and de-risks, its cost of capital drifts
# down toward that of an established growth company. 10% is the friendly
# end of the defensible 10-15% range for a beta-3+ stock.        [neutral: 0.11]
WACC = 0.10

# ---- Operating margin TARGET in Year 5 ---------------------------------------
# The model ramps the operating margin in a straight line from today's
# level (near minus 500%) to this Year-5 target. Optimistic view: at ~$2B revenue, IonQ
# reaches 18%, the territory of successful hardware/platform companies
# (semis and hardware leaders settle at 15-25% at scale).
#                                                                [neutral: 0.10]
TARGET_OPERATING_MARGIN = 0.18

# ---- Tax rate (applied only when EBIT is positive) ---------------------------
# IonQ has large accumulated losses (NOLs) so real cash taxes will be lower
# for years; 21% is the conservative US statutory baseline.      [neutral: 0.21]
TAX_RATE = 0.21

# ---- Capital expenditure as a % of revenue -----------------------------------
# Unchanged from baseline: even in the bull case, building quantum
# datacenters and foundry capacity costs real money.             [neutral: 0.08]
CAPEX_PCT_REVENUE = 0.08

# ---- Depreciation & amortization as a % of revenue ---------------------------
# D&A is a NON-CASH expense, so the DCF adds it back to profit when
# building free cash flow (FCF = NOPAT + D&A - CapEx - change in NWC).
# It is set slightly BELOW CapEx (6% vs 8%) on purpose: a growing company
# invests in new assets faster than its old ones depreciate. As growth
# matures, the two converge. Unchanged in the bull case, this is a
# bookkeeping ratio, not a bet on the business.          [neutral: 0.06]
DEPRECIATION_PCT_REVENUE = 0.06

# ---- Net working capital: cash absorbed per $1 of NEW revenue ----------------
# 0.05 means every incremental $100 of revenue ties up $5 of cash in
# receivables/inventory net of payables.                         [neutral: 0.05]
NWC_PCT_OF_REVENUE_CHANGE = 0.05

# ---- Annual share dilution ----------------------------------------------------
# Optimistic view: with ~$2B already banked, IonQ can fund the plan with
# only routine stock-comp dilution rather than heavy ATM issuance.
# (Be aware: the historical share-count growth has run well ABOVE this,
# this is a bullish assumption.)                       [neutral: 0.10]
ANNUAL_SHARE_DILUTION = 0.08

# ---- Exit EV/EBITDA multiple (terminal value) ---------------------------------
# Optimistic view: in Year 5 the market still treats IonQ as a category
# leader and pays 30x EBITDA, the premium end of what mature growth
# leaders command.                                               [neutral: 25.0]
EXIT_EV_EBITDA_MULTIPLE = 30.0

# ---- Terminal value method: "gordon" or "exit_multiple" ----------------------
# Optimistic view uses the EXIT MULTIPLE: it values Year-5 IonQ on its
# SCALE (EBITDA x multiple), which suits a company whose cash flow
# crosses zero in the final forecast year. Gordon Growth would anchor the whole valuation to
# a single barely-positive Year-5 FCF and structurally lowball the story.
#                                                           [neutral: "gordon"]
TERMINAL_METHOD = "exit_multiple"

# ---- Peer group for relative valuation ---------------------------------------
# Public quantum pure-plays (researched):
#   RGTI - Rigetti Computing (superconducting qubits)
#   QBTS - D-Wave Quantum    (quantum annealing)
#   QUBT - Quantum Computing Inc (photonics)
# Big diversified players (IBM, GOOGL, MSFT) also compete but quantum is a
# rounding error in their financials, so multiples aren't comparable.
# Quantinuum and PsiQuantum are private -> no public data.
PEER_TICKERS = ["RGTI", "QBTS", "QUBT"]

FORECAST_YEARS = 5

print("Assumptions loaded: OPTIMISTIC (bull-case) configuration.")
print("Neutral baseline values are shown in [brackets] in each comment.")

# ==============================================================================
# SECTION 2: SMALL UTILITIES
# ------------------------------------------------------------------------------
# Helpers that make the rest of the code shorter and safer. Yahoo Finance
# data is often incomplete for small caps, so EVERY lookup goes through a
# "safe" function that returns None instead of crashing.
# ==============================================================================

def safe_info(info: dict, key: str, default=None):
    """Read a key from yfinance's .info dict without crashing."""
    try:
        val = info.get(key, default)
        if val is None or (isinstance(val, float) and np.isnan(val)):
            return default
        return val
    except Exception:
        return default


def find_row(df: pd.DataFrame, aliases: list):
    """
    Financial-statement row names vary between yfinance versions
    (e.g. 'Total Revenue' vs 'TotalRevenue'). Try a list of aliases and
    return the first matching row as a Series (oldest -> newest), else None.
    """
    if df is None or df.empty:
        return None
    for name in aliases:
        if name in df.index:
            s = df.loc[name].dropna()
            if len(s) > 0:
                return s.sort_index()          # oldest -> newest
    return None


def fmt_money(x, decimals=1):
    """Format large dollar amounts as $1.2B / $340.5M etc."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "N/A"
    absx = abs(x)
    if absx >= 1e12:
        return f"${x/1e12:,.{decimals}f}T"
    if absx >= 1e9:
        return f"${x/1e9:,.{decimals}f}B"
    if absx >= 1e6:
        return f"${x/1e6:,.{decimals}f}M"
    if absx >= 1e3:
        return f"${x/1e3:,.{decimals}f}K"
    return f"${x:,.{decimals}f}"


def fmt_pct(x, decimals=1):
    """Format a decimal as a percentage string."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "N/A"
    return f"{x*100:,.{decimals}f}%"


def banner(title: str):
    """Pretty section banner in the output."""
    print("\n" + "=" * 78)
    print(f" {title}")
    print("=" * 78)

# ==============================================================================
# SECTION 3: DATA COLLECTION (yfinance)
# ------------------------------------------------------------------------------
# Pulls: income statement, balance sheet, cash-flow statement, market data,
# and 5 years of price history. Everything is packed into one dictionary
# ("data") that the rest of the model consumes.
# ==============================================================================

def collect_company_data(ticker_symbol: str) -> dict:
    """Download and organize all fundamental + market data for one ticker."""
    print(f"\nDownloading data for {ticker_symbol} from Yahoo Finance ...")
    tk = yf.Ticker(ticker_symbol)

    # ---- Market snapshot (single values) -------------------------------------
    try:
        info = tk.info or {}
    except Exception:
        info = {}

    # ---- Financial statements (annual, up to 4 years) ------------------------
    try:
        income = tk.financials          # income statement
    except Exception:
        income = pd.DataFrame()
    try:
        balance = tk.balance_sheet
    except Exception:
        balance = pd.DataFrame()
    try:
        cashflow = tk.cashflow
    except Exception:
        cashflow = pd.DataFrame()

    # ---- 5 years of daily prices ---------------------------------------------
    try:
        prices = tk.history(period="5y")
    except Exception:
        prices = pd.DataFrame()

    # ---- Extract key statement rows (Series, oldest -> newest) ---------------
    revenue_hist   = find_row(income, ["Total Revenue", "TotalRevenue", "Revenues"])
    gross_hist     = find_row(income, ["Gross Profit", "GrossProfit"])
    op_income_hist = find_row(income, ["Operating Income", "OperatingIncome",
                                       "Total Operating Income As Reported"])
    net_income_hist = find_row(income, ["Net Income", "NetIncome",
                                        "Net Income Common Stockholders"])
    ebitda_hist    = find_row(income, ["EBITDA", "Normalized EBITDA"])
    interest_hist  = find_row(income, ["Interest Expense", "InterestExpense"])

    ocf_hist   = find_row(cashflow, ["Operating Cash Flow", "OperatingCashFlow",
                                     "Total Cash From Operating Activities"])
    capex_hist = find_row(cashflow, ["Capital Expenditure", "CapitalExpenditure",
                                     "Capital Expenditures"])
    fcf_hist   = find_row(cashflow, ["Free Cash Flow", "FreeCashFlow"])

    # Free cash flow: prefer the reported row; otherwise build it as
    # Operating Cash Flow + CapEx (capex is reported as a negative number).
    if fcf_hist is None and ocf_hist is not None and capex_hist is not None:
        common = ocf_hist.index.intersection(capex_hist.index)
        fcf_hist = (ocf_hist[common] + capex_hist[common]).sort_index()

    cash_hist = find_row(balance, ["Cash Cash Equivalents And Short Term Investments",
                                   "Cash And Cash Equivalents",
                                   "CashAndCashEquivalents"])
    debt_hist = find_row(balance, ["Total Debt", "TotalDebt"])
    equity_hist = find_row(balance, ["Stockholders Equity", "StockholdersEquity",
                                     "Total Stockholder Equity"])
    invested_cap_hist = find_row(balance, ["Invested Capital", "InvestedCapital"])

    # ---- Latest single values, with .info fallbacks ---------------------------
    def latest(series):
        return float(series.iloc[-1]) if series is not None and len(series) else None

    current_price = safe_info(info, "currentPrice",
                              safe_info(info, "regularMarketPrice"))
    if current_price is None and not prices.empty:
        current_price = float(prices["Close"].iloc[-1])

    shares_out = safe_info(info, "sharesOutstanding")
    total_cash = safe_info(info, "totalCash", latest(cash_hist))
    total_debt = safe_info(info, "totalDebt", latest(debt_hist))
    if total_debt is None:
        total_debt = 0.0

    # TTM revenue is the best "current" revenue base for the forecast.
    revenue_ttm = safe_info(info, "totalRevenue", latest(revenue_hist))
    ebitda_ttm  = safe_info(info, "ebitda", latest(ebitda_hist))

    data = {
        "ticker": ticker_symbol,
        "info": info,
        "prices": prices,
        # statement history (Series or None)
        "revenue_hist": revenue_hist,
        "gross_hist": gross_hist,
        "op_income_hist": op_income_hist,
        "net_income_hist": net_income_hist,
        "ebitda_hist": ebitda_hist,
        "interest_hist": interest_hist,
        "fcf_hist": fcf_hist,
        "cash_hist": cash_hist,
        "debt_hist": debt_hist,
        "equity_hist": equity_hist,
        "invested_cap_hist": invested_cap_hist,
        # snapshot values
        "current_price": current_price,
        "shares_out": shares_out,
        "total_cash": total_cash,
        "total_debt": total_debt,
        "revenue_ttm": revenue_ttm,
        "ebitda_ttm": ebitda_ttm,
        "net_income_ttm": safe_info(info, "netIncomeToCommon", latest(net_income_hist)),
        "beta": safe_info(info, "beta"),
        "trailing_pe": safe_info(info, "trailingPE"),
        "forward_pe": safe_info(info, "forwardPE"),
        "ev_ebitda": safe_info(info, "enterpriseToEbitda"),
        "price_sales": safe_info(info, "priceToSalesTrailing12Months"),
        "market_cap": safe_info(info, "marketCap"),
        "enterprise_value": safe_info(info, "enterpriseValue"),
        "trailing_eps": safe_info(info, "trailingEps"),
        "fcf_ttm": safe_info(info, "freeCashflow", latest(fcf_hist)),
        "roe_reported": safe_info(info, "returnOnEquity"),
        "company_name": safe_info(info, "longName", ticker_symbol),
    }
    print(f"  -> Done: {data['company_name']} | price = {data['current_price']}")
    return data


def derive_metrics(data: dict) -> dict:
    """Compute growth rates, margins, ROIC/ROE etc. from the raw history."""
    m = {}

    rev = data["revenue_hist"]
    # ---- Historical year-over-year revenue growth -----------------------------
    if rev is not None and len(rev) >= 2:
        m["revenue_growth_hist"] = rev.pct_change().dropna()      # Series
        m["revenue_cagr"] = (rev.iloc[-1] / rev.iloc[0]) ** (1 / (len(rev) - 1)) - 1 \
            if rev.iloc[0] > 0 else None
    else:
        m["revenue_growth_hist"] = None
        m["revenue_cagr"] = None

    # ---- Margin history (as % of revenue) -------------------------------------
    def margin_series(numerator):
        if numerator is None or rev is None:
            return None
        common = numerator.index.intersection(rev.index)
        if len(common) == 0:
            return None
        return (numerator[common] / rev[common]).sort_index()

    m["gross_margin_hist"] = margin_series(data["gross_hist"])
    m["op_margin_hist"]    = margin_series(data["op_income_hist"])
    m["net_margin_hist"]   = margin_series(data["net_income_hist"])

    m["gross_margin_now"] = float(m["gross_margin_hist"].iloc[-1]) \
        if m["gross_margin_hist"] is not None else None
    m["op_margin_now"] = float(m["op_margin_hist"].iloc[-1]) \
        if m["op_margin_hist"] is not None else None

    # ---- FCF growth ------------------------------------------------------------
    fcf = data["fcf_hist"]
    m["fcf_growth_hist"] = fcf.pct_change().dropna() if fcf is not None and len(fcf) >= 2 else None

    # ---- ROE: net income / shareholders' equity -------------------------------
    ni = data["net_income_hist"]; eq = data["equity_hist"]
    if data["roe_reported"] is not None:
        m["roe"] = data["roe_reported"]
    elif ni is not None and eq is not None and len(eq) and float(eq.iloc[-1]) != 0:
        m["roe"] = float(ni.iloc[-1]) / float(eq.iloc[-1])
    else:
        m["roe"] = None

    # ---- ROIC: NOPAT / invested capital ---------------------------------------
    # NOPAT = EBIT x (1 - tax). Invested capital = debt + equity - cash
    # (or the reported "Invested Capital" row when available).
    op = data["op_income_hist"]
    ic = None
    if data["invested_cap_hist"] is not None and len(data["invested_cap_hist"]):
        ic = float(data["invested_cap_hist"].iloc[-1])
    elif eq is not None and len(eq):
        cash_v = data["total_cash"] or 0.0
        ic = (data["total_debt"] or 0.0) + float(eq.iloc[-1]) - cash_v
    if op is not None and len(op) and ic not in (None, 0):
        ebit_now = float(op.iloc[-1])
        nopat_now = ebit_now * (1 - TAX_RATE) if ebit_now > 0 else ebit_now
        m["roic"] = nopat_now / ic
    else:
        m["roic"] = None

    # ---- Interest coverage: EBIT / interest expense ---------------------------
    ie = data["interest_hist"]
    if op is not None and len(op) and ie is not None and len(ie) and float(ie.iloc[-1]) != 0:
        m["interest_coverage"] = float(op.iloc[-1]) / abs(float(ie.iloc[-1]))
    else:
        m["interest_coverage"] = None

    # ---- Net cash position ------------------------------------------------------
    if data["total_cash"] is not None:
        m["net_cash"] = data["total_cash"] - (data["total_debt"] or 0.0)
    else:
        m["net_cash"] = None

    # ---- Cash runway: net cash / annual FCF burn --------------------------------
    fcf_now = data["fcf_ttm"]
    if m["net_cash"] is not None and fcf_now is not None and fcf_now < 0:
        m["cash_runway_years"] = m["net_cash"] / abs(fcf_now)
    else:
        m["cash_runway_years"] = None

    # ---- Price / FCF -------------------------------------------------------------
    if data["market_cap"] and fcf_now and fcf_now > 0:
        m["price_fcf"] = data["market_cap"] / fcf_now
    else:
        m["price_fcf"] = None

    return m

# ==============================================================================
# SECTION 4: AUTOMATIC KPI ANALYSIS
# ------------------------------------------------------------------------------
# Each KPI gets a traffic-light grade + one-line explanation, tuned with
# thresholds that make sense for a hyper-growth, pre-profit tech company.
# ==============================================================================

STRONG, NEUTRAL, WEAK = "\U0001F7E2 Strong", "\U0001F7E1 Neutral", "\U0001F534 Weak"


def analyze_kpis(data: dict, m: dict) -> pd.DataFrame:
    """Grade 11 KPIs and explain each in plain English."""
    rows = []

    def add(kpi, value_str, grade, explanation):
        rows.append({"KPI": kpi, "Value": value_str,
                     "Rating": grade, "Explanation": explanation})

    # 1. Revenue growth trend ---------------------------------------------------
    g = m["revenue_growth_hist"]
    if g is not None and len(g):
        latest_g = float(g.iloc[-1])
        grade = STRONG if latest_g > 0.30 else NEUTRAL if latest_g > 0.10 else WEAK
        add("Revenue growth (latest YoY)", fmt_pct(latest_g), grade,
            "Hyper-growth (>30%) is the core of the IonQ story."
            if grade == STRONG else
            "Growth below 30% would question the hyper-growth narrative.")
    else:
        add("Revenue growth", "N/A", NEUTRAL, "Insufficient history reported.")

    # 2. Gross margin trend -------------------------------------------------------
    gm = m["gross_margin_hist"]
    if gm is not None and len(gm):
        gm_now = float(gm.iloc[-1])
        improving = len(gm) >= 2 and gm_now > float(gm.iloc[0])
        grade = STRONG if gm_now > 0.5 else NEUTRAL if gm_now > 0.2 else WEAK
        add("Gross margin", fmt_pct(gm_now), grade,
            ("Healthy for early-stage hardware; " if gm_now > 0.4 else
             "Thin for a tech company; ") +
            ("trend improving." if improving else "trend not improving."))
    else:
        add("Gross margin", "N/A", NEUTRAL, "Not reported.")

    # 3. Operating margin ----------------------------------------------------------
    om = m["op_margin_now"]
    if om is not None:
        grade = STRONG if om > 0.15 else NEUTRAL if om > 0 else WEAK
        add("Operating margin", fmt_pct(om), grade,
            "Losses exceed revenue several times over, standard for "
            "pre-commercial quantum. The valuation rests on future execution." if om < -0.5 else
            "Approaching break-even." if om <= 0 else "Profitable operations.")
    else:
        add("Operating margin", "N/A", NEUTRAL, "Not reported.")

    # 4. Free cash flow ---------------------------------------------------------------
    fcf_now = data["fcf_ttm"]
    if fcf_now is not None:
        grade = STRONG if fcf_now > 0 else WEAK
        runway = m["cash_runway_years"]
        runway_txt = f" Cash runway ~{runway:,.1f} years at current burn." \
            if runway is not None else ""
        add("Free cash flow (TTM)", fmt_money(fcf_now), grade,
            ("Positive FCF: self-funding." if fcf_now > 0 else
             "Burning cash; depends on capital markets.") + runway_txt)
    else:
        add("Free cash flow", "N/A", NEUTRAL, "Not reported.")

    # 5. ROIC ---------------------------------------------------------------------------
    roic = m["roic"]
    if roic is not None:
        grade = STRONG if roic > 0.15 else NEUTRAL if roic > 0.05 else WEAK
        add("ROIC", fmt_pct(roic), grade,
            "Negative returns on capital are expected pre-scale; watch for the "
            "inflection." if roic < 0 else "Returns exceed typical cost of capital."
            if roic > 0.10 else "Modest returns on invested capital.")
    else:
        add("ROIC", "N/A", NEUTRAL, "Cannot compute from available data.")

    # 6. ROE ----------------------------------------------------------------------------
    roe = m["roe"]
    if roe is not None:
        grade = STRONG if roe > 0.15 else NEUTRAL if roe > 0 else WEAK
        # A positive ROE while operations lose money usually comes from
        # non-operating items (e.g. warrant fair-value gains). Flag it.
        op_loss = m["op_margin_now"] is not None and m["op_margin_now"] < 0
        if roe > 0 and op_loss:
            grade = NEUTRAL
            roe_note = ("Positive ROE despite operating losses. Accounting "
                        "gains produce it, not the core business.")
        elif roe < 0:
            roe_note = "Negative equity returns reflect ongoing losses."
        else:
            roe_note = "Positive returns for shareholders."
        add("ROE", fmt_pct(roe), grade, roe_note)
    else:
        add("ROE", "N/A", NEUTRAL, "Cannot compute from available data.")

    # 7. Debt level -----------------------------------------------------------------------
    debt = data["total_debt"] or 0.0
    mcap = data["market_cap"]
    if mcap:
        debt_ratio = debt / mcap
        grade = STRONG if debt_ratio < 0.10 else NEUTRAL if debt_ratio < 0.40 else WEAK
        add("Debt level", f"{fmt_money(debt)} ({fmt_pct(debt_ratio)} of mkt cap)",
            grade, "Minimal leverage. Dilution, not debt, is the balance-sheet risk."
            if debt_ratio < 0.10 else "Moderate leverage." if debt_ratio < 0.40
            else "High leverage for a cash-burning company.")
    else:
        add("Debt level", fmt_money(debt), NEUTRAL, "Market cap unavailable.")

    # 8. Cash position -----------------------------------------------------------------------
    nc = m["net_cash"]
    if nc is not None:
        grade = STRONG if nc > 0 and (m["cash_runway_years"] is None or
                                      m["cash_runway_years"] > 3) \
            else NEUTRAL if nc > 0 else WEAK
        add("Net cash position", fmt_money(nc), grade,
            "Strong war chest funds years of R&D without forced dilution."
            if grade == STRONG else
            "Positive but limited relative to burn." if nc > 0 else
            "Net debt position, risky while unprofitable.")
    else:
        add("Cash position", "N/A", NEUTRAL, "Not reported.")

    # 9. Interest coverage --------------------------------------------------------------------
    cov = m["interest_coverage"]
    if cov is not None:
        grade = STRONG if cov > 5 else NEUTRAL if cov > 1.5 else WEAK
        add("Interest coverage", f"{cov:,.1f}x", grade,
            "EBIT comfortably covers interest." if cov > 5 else
            "Coverage adequate." if cov > 1.5 else
            "Operating losses don't cover interest; cash reserves fund it.")
    else:
        add("Interest coverage", "N/A", NEUTRAL,
            "Little/no debt or no interest expense reported.")

    # 10. Valuation multiples ---------------------------------------------------------------------
    ps = data["price_sales"]
    if ps is not None:
        grade = STRONG if ps < 8 else NEUTRAL if ps < 20 else WEAK
        add("Valuation (P/S)", f"{ps:,.1f}x", grade,
            "Extreme sales multiple. The price already assumes enormous growth."
            if ps >= 20 else "Rich but not extreme for hyper-growth."
            if ps >= 8 else "Reasonable sales multiple.")
    else:
        add("Valuation multiples", "N/A", NEUTRAL, "Not available.")

    # 11. Earnings growth ------------------------------------------------------------------------
    ni = data["net_income_hist"]
    if ni is not None and len(ni) >= 2:
        ni_first, ni_last = float(ni.iloc[0]), float(ni.iloc[-1])
        losses_shrinking = ni_last > ni_first          # less negative = improving
        grade = STRONG if ni_last > 0 and ni_last > ni_first else \
            NEUTRAL if losses_shrinking else WEAK
        add("Earnings trend", f"{fmt_money(ni_first)} -> {fmt_money(ni_last)}",
            grade, "Profitable and growing." if ni_last > 0 else
            "Losses narrowing, the right direction." if losses_shrinking else
            "Losses widening as investment scales up.")
    else:
        add("Earnings growth", "N/A", NEUTRAL, "Insufficient history.")

    return pd.DataFrame(rows)

# ==============================================================================
# SECTION 5: DCF VALUATION MODEL
# ------------------------------------------------------------------------------
# 5-year explicit forecast + terminal value. The engine is a pure function of
# its inputs so the sensitivity analysis (Section 7) can reuse it.
# ==============================================================================

def run_dcf(base_revenue: float,
            growth_rates: list,
            start_margin: float,
            target_margin: float,
            wacc: float,
            terminal_growth: float,
            tax_rate: float,
            capex_pct: float,
            dep_pct: float,
            nwc_pct: float,
            cash: float,
            debt: float,
            shares: float,
            dilution: float,
            exit_multiple: float,
            terminal_method: str = "gordon",
            verbose: bool = False):
    """
    Build the 5-year forecast and return (fair_value_per_share, detail_dict).

    Margin path: linear ramp from `start_margin` (today, clamped at -100%)
    to `target_margin` in Year 5, the "path to profitability".
    """
    years = len(growth_rates)
    # Clamp today's margin at -100% so a -300% starting margin doesn't
    # produce absurd forecast losses. (Comment in Section 1 explains.)
    start_margin = max(start_margin if start_margin is not None else -0.50, -1.00)
    margin_path = np.linspace(start_margin, target_margin, years + 1)[1:]

    rows = []
    rev_prev = base_revenue
    pv_sum = 0.0
    fcf_final = ebitda_final = None

    for i in range(years):
        yr = i + 1
        revenue = rev_prev * (1 + growth_rates[i])
        ebit = revenue * margin_path[i]
        taxes = max(ebit, 0.0) * tax_rate           # no tax benefit modeled on losses
        nopat = ebit - taxes
        dep = revenue * dep_pct
        capex = revenue * capex_pct
        delta_nwc = (revenue - rev_prev) * nwc_pct  # cash tied up by growth
        fcf = nopat + dep - capex - delta_nwc
        pv = fcf / ((1 + wacc) ** yr)
        pv_sum += pv
        rows.append({"Year": f"Y{yr}", "Revenue": revenue, "EBIT": ebit,
                     "Taxes": taxes, "NOPAT": nopat, "D&A": dep,
                     "CapEx": capex, "ΔNWC": delta_nwc, "FCF": fcf, "PV of FCF": pv})
        rev_prev = revenue
        fcf_final = fcf
        ebitda_final = ebit + dep

    # ---- Terminal value ----------------------------------------------------------
    method_used = terminal_method
    if terminal_method == "gordon" and (fcf_final is None or fcf_final <= 0):
        method_used = "exit_multiple"      # Gordon breaks on negative FCF
        if verbose:
            print("  [note] Year-5 FCF <= 0, switching terminal value to exit multiple.")

    if method_used == "gordon":
        if wacc - terminal_growth < 0.005:            # guard: g must be < WACC
            return np.nan, None
        tv = fcf_final * (1 + terminal_growth) / (wacc - terminal_growth)
    else:
        tv = (ebitda_final if ebitda_final and ebitda_final > 0 else 0.0) * exit_multiple

    pv_tv = tv / ((1 + wacc) ** years)

    # ---- Enterprise -> equity -> per share ----------------------------------------
    enterprise_value = pv_sum + pv_tv
    equity_value = enterprise_value + (cash or 0.0) - (debt or 0.0)
    diluted_shares = shares * ((1 + dilution) ** years)
    fair_value = max(equity_value, 0.0) / diluted_shares if diluted_shares else np.nan

    detail = {
        "forecast": pd.DataFrame(rows).set_index("Year"),
        "pv_fcf_sum": pv_sum,
        "terminal_value": tv,
        "pv_terminal": pv_tv,
        "terminal_method": method_used,
        "enterprise_value": enterprise_value,
        "equity_value": equity_value,
        "diluted_shares": diluted_shares,
        "fair_value": fair_value,
    }
    return fair_value, detail

# ==============================================================================
# SECTION 6: RELATIVE VALUATION (PEER COMPARISON)
# ==============================================================================

def relative_valuation(main_data: dict, peer_tickers: list) -> pd.DataFrame:
    """Build a multiples table for IONQ vs public quantum peers."""
    def multiples_for(d: dict) -> dict:
        fcf = d.get("fcf_ttm")
        mcap = d.get("market_cap")
        return {
            "Company": d.get("company_name", d["ticker"]),
            "Ticker": d["ticker"],
            "Mkt Cap": fmt_money(mcap),
            "P/E": f"{d['trailing_pe']:,.1f}x" if d.get("trailing_pe") and d["trailing_pe"] > 0 else "N/M",
            "Fwd P/E": f"{d['forward_pe']:,.1f}x" if d.get("forward_pe") and d["forward_pe"] > 0 else "N/M",
            "EV/EBITDA": f"{d['ev_ebitda']:,.1f}x" if d.get("ev_ebitda") and d["ev_ebitda"] > 0 else "N/M",
            "P/S": f"{d['price_sales']:,.1f}x" if d.get("price_sales") else "N/A",
            "P/FCF": f"{mcap/fcf:,.1f}x" if mcap and fcf and fcf > 0 else "N/M",
        }

    rows = [multiples_for(main_data)]
    for t in peer_tickers:
        try:
            rows.append(multiples_for(collect_company_data(t)))
        except Exception as e:
            print(f"  [warn] Could not fetch peer {t}: {e}")
    df = pd.DataFrame(rows).set_index("Ticker")
    # "N/M" = Not Meaningful: negative earnings/EBITDA/FCF make the ratio
    # meaningless, the norm across pre-profit quantum pure-plays.
    return df

# ==============================================================================
# SECTION 7: SENSITIVITY ANALYSIS
# ==============================================================================

def sensitivity_table(data: dict, m: dict) -> pd.DataFrame:
    """
    Fair value per share across WACC (rows) x terminal growth (cols).

    NOTE: this grid ALWAYS uses the Gordon Growth terminal value, even if
    TERMINAL_METHOD is "exit_multiple". Otherwise the terminal-growth axis
    would have no effect and every column would be identical.
    """
    waccs = np.arange(0.07, 0.1201, 0.01)          # 7% -> 12%
    growths = np.arange(0.02, 0.0501, 0.005)       # 2% -> 5%
    grid = {}
    for g in growths:
        col = []
        for w in waccs:
            fv, _ = run_dcf(
                base_revenue=data["revenue_ttm"],
                growth_rates=[REVENUE_GROWTH_Y1, REVENUE_GROWTH_Y2,
                              REVENUE_GROWTH_Y3, REVENUE_GROWTH_Y4,
                              REVENUE_GROWTH_Y5],
                start_margin=m["op_margin_now"],
                target_margin=TARGET_OPERATING_MARGIN,
                wacc=w, terminal_growth=g, tax_rate=TAX_RATE,
                capex_pct=CAPEX_PCT_REVENUE, dep_pct=DEPRECIATION_PCT_REVENUE,
                nwc_pct=NWC_PCT_OF_REVENUE_CHANGE,
                cash=data["total_cash"], debt=data["total_debt"],
                shares=data["shares_out"], dilution=ANNUAL_SHARE_DILUTION,
                exit_multiple=EXIT_EV_EBITDA_MULTIPLE,
                terminal_method="gordon",   # keep g-axis meaningful (see docstring)
            )
            col.append(fv)
        grid[f"g={g*100:.1f}%"] = col
    return pd.DataFrame(grid, index=[f"WACC={w*100:.0f}%" for w in waccs])

# ==============================================================================
# SECTION 8: CHARTS
# ------------------------------------------------------------------------------
# Every chart is shown on screen AND saved as a PNG in CHARTS_DIR, so you
# can embed the images in reports/READMEs without screenshotting. In Colab
# the files appear in the file pane (folder icon, left sidebar).
# ==============================================================================

SAVE_CHARTS = True            # set False to only display, not save
CHARTS_DIR = "docs/charts"    # created automatically if missing


def _show(filename: str):
    """Save the current figure (if enabled), then display it."""
    if SAVE_CHARTS:
        import os
        os.makedirs(CHARTS_DIR, exist_ok=True)
        plt.savefig(os.path.join(CHARTS_DIR, filename),
                    dpi=150, bbox_inches="tight")
    plt.show()


def make_charts(data: dict, m: dict, dcf: dict, sens: pd.DataFrame):
    """Draw the 7 charts required by the model, one figure each."""
    fc = dcf["forecast"]
    price = data["current_price"]
    fair = dcf["fair_value"]

    # 1. Revenue forecast --------------------------------------------------------
    plt.figure(figsize=(9, 4.5))
    plt.bar(fc.index, fc["Revenue"] / 1e6, color="#2563eb")
    plt.title(f"{data['ticker']}: 5-Year Revenue Forecast")
    plt.ylabel("Revenue ($M)")
    for i, v in enumerate(fc["Revenue"] / 1e6):
        plt.text(i, v, f"${v:,.0f}M", ha="center", va="bottom", fontsize=9)
    plt.tight_layout(); _show("01_revenue_forecast.png")

    # 2. Free cash flow forecast ---------------------------------------------------
    plt.figure(figsize=(9, 4.5))
    colors = ["#16a34a" if v > 0 else "#dc2626" for v in fc["FCF"]]
    plt.bar(fc.index, fc["FCF"] / 1e6, color=colors)
    plt.axhline(0, color="black", lw=0.8)
    plt.title(f"{data['ticker']}: Forecast Free Cash Flow")
    plt.ylabel("FCF ($M)")
    plt.tight_layout(); _show("02_fcf_forecast.png")

    # 3. Historical revenue growth --------------------------------------------------
    g = m["revenue_growth_hist"]
    if g is not None and len(g):
        plt.figure(figsize=(9, 4.5))
        labels = [d.strftime("%Y") if hasattr(d, "strftime") else str(d) for d in g.index]
        plt.bar(labels, g.values * 100, color="#7c3aed")
        plt.title(f"{data['ticker']}: Historical Revenue Growth (YoY)")
        plt.ylabel("Growth (%)")
        plt.tight_layout(); _show("03_revenue_growth_history.png")

    # 4. Historical margins ------------------------------------------------------------
    plt.figure(figsize=(9, 4.5))
    plotted = False
    for series, label, color in [(m["gross_margin_hist"], "Gross margin", "#16a34a"),
                                 (m["op_margin_hist"], "Operating margin", "#dc2626"),
                                 (m["net_margin_hist"], "Net margin", "#2563eb")]:
        if series is not None and len(series):
            labels = [d.strftime("%Y") if hasattr(d, "strftime") else str(d)
                      for d in series.index]
            plt.plot(labels, series.values * 100, marker="o", label=label, color=color)
            plotted = True
    if plotted:
        plt.axhline(0, color="black", lw=0.8)
        plt.title(f"{data['ticker']}: Historical Margins")
        plt.ylabel("Margin (%)"); plt.legend()
        plt.tight_layout(); _show("04_margin_history.png")
    else:
        plt.close()

    # 5. DCF sensitivity heatmap ----------------------------------------------------------
    plt.figure(figsize=(10, 5))
    sns.heatmap(sens, annot=True, fmt=",.2f", cmap="RdYlGn",
                center=price if price else None,
                cbar_kws={"label": "Fair value per share ($)"})
    plt.title(f"{data['ticker']}: DCF Sensitivity: WACC vs Terminal Growth\n"
              f"(green = above current price {f'${price:,.2f}' if price else ''})")
    plt.tight_layout(); _show("05_dcf_sensitivity_heatmap.png")

    # 6. Intrinsic value vs current price ---------------------------------------------------
    plt.figure(figsize=(7, 4.5))
    bars = plt.bar(["Current Price", "Intrinsic Value (DCF)"],
                   [price or 0, fair or 0], color=["#64748b", "#2563eb"])
    for b in bars:
        plt.text(b.get_x() + b.get_width() / 2, b.get_height(),
                 f"${b.get_height():,.2f}", ha="center", va="bottom")
    plt.title(f"{data['ticker']}: Price vs DCF Intrinsic Value")
    plt.ylabel("$ per share")
    plt.tight_layout(); _show("06_price_vs_intrinsic_value.png")

    # 7. Historical stock price -----------------------------------------------------------------
    if data["prices"] is not None and not data["prices"].empty:
        plt.figure(figsize=(10, 4.5))
        plt.plot(data["prices"].index, data["prices"]["Close"], color="#2563eb", lw=1.2)
        if fair and not np.isnan(fair):
            plt.axhline(fair, color="#16a34a", ls="--",
                        label=f"DCF intrinsic value ${fair:,.2f}")
            plt.legend()
        plt.title(f"{data['ticker']}: 5-Year Price History")
        plt.ylabel("Price ($)")
        plt.gca().yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
        plt.tight_layout(); _show("07_price_history.png")

# ==============================================================================
# SECTION 9: INVESTMENT SUMMARY (BULL / BASE / BEAR)
# ------------------------------------------------------------------------------
# Bull and bear cases come from RE-RUNNING the DCF with
# better/worse assumptions, so the scenario values are internally consistent.
# ==============================================================================

# Scenario deltas vs the base case. The exit multiple is scenario-specific
# because valuation multiples EXPAND in bull markets and COMPRESS in bear
# markets, and because the DCF falls back to the exit multiple whenever a
# scenario's Year-5 FCF is negative, a single generous multiple could make
# the bear case absurdly worth MORE than the base case.
BULL_SHIFTS = {"growth_shift": +0.10, "margin_shift": +0.05,
               "wacc_shift": -0.01, "exit_multiple": EXIT_EV_EBITDA_MULTIPLE * 1.2}
BEAR_SHIFTS = {"growth_shift": -0.15, "margin_shift": -0.05,
               "wacc_shift": +0.01, "exit_multiple": EXIT_EV_EBITDA_MULTIPLE * 0.5}


def scenario(data, m, growth_shift, margin_shift, wacc_shift,
             exit_multiple=EXIT_EV_EBITDA_MULTIPLE):
    """Re-run the DCF with shifted assumptions; returns fair value / share."""
    fv, _ = run_dcf(
        base_revenue=data["revenue_ttm"],
        growth_rates=[max(g + growth_shift, -0.5) for g in
                      [REVENUE_GROWTH_Y1, REVENUE_GROWTH_Y2, REVENUE_GROWTH_Y3,
                       REVENUE_GROWTH_Y4, REVENUE_GROWTH_Y5]],
        start_margin=m["op_margin_now"],
        target_margin=TARGET_OPERATING_MARGIN + margin_shift,
        wacc=max(WACC + wacc_shift, TERMINAL_GROWTH + 0.02),
        terminal_growth=TERMINAL_GROWTH, tax_rate=TAX_RATE,
        capex_pct=CAPEX_PCT_REVENUE, dep_pct=DEPRECIATION_PCT_REVENUE,
        nwc_pct=NWC_PCT_OF_REVENUE_CHANGE,
        cash=data["total_cash"], debt=data["total_debt"],
        shares=data["shares_out"], dilution=ANNUAL_SHARE_DILUTION,
        exit_multiple=exit_multiple, terminal_method=TERMINAL_METHOD)
    return fv


def investment_summary(data: dict, m: dict, dcf: dict, kpis: pd.DataFrame):
    """Print bull/base/bear cases, strengths, risks and key takeaways."""
    price = data["current_price"]
    base_fv = dcf["fair_value"]
    bull_fv = scenario(data, m, **BULL_SHIFTS)
    bear_fv = scenario(data, m, **BEAR_SHIFTS)

    def vs_price(fv):
        if price and fv and not np.isnan(fv):
            return f"${fv:,.2f} ({(fv/price-1)*100:+,.0f}% vs price)"
        return "N/A"

    banner("INVESTMENT SUMMARY")
    print(f"""
BULL CASE  -> {vs_price(bull_fv)}
   Growth {BULL_SHIFTS['growth_shift']*100:+.0f}pp/yr, Year-5 operating margin {fmt_pct(TARGET_OPERATING_MARGIN+BULL_SHIFTS['margin_shift'])},
   WACC {fmt_pct(max(WACC+BULL_SHIFTS['wacc_shift'],0))}. Quantum advantage arrives on schedule; IonQ's
   trapped-ion roadmap (higher fidelity, #AQ scaling) wins enterprise share and
   cloud partnerships (AWS Braket, Azure Quantum, Google Cloud) drive bookings.

BASE CASE  -> {vs_price(base_fv)}
   Assumptions exactly as set in SECTION 1, which currently holds
   the OPTIMISTIC configuration. This "base" already assumes strong
   execution with margins reaching {fmt_pct(TARGET_OPERATING_MARGIN)} by Year 5. The bull/bear
   bands below stretch that stance further in each direction.

BEAR CASE  -> {vs_price(bear_fv)}
   Growth {BEAR_SHIFTS['growth_shift']*100:+.0f}pp/yr, margins {fmt_pct(TARGET_OPERATING_MARGIN+BEAR_SHIFTS['margin_shift'])} by Y5, WACC {fmt_pct(WACC+BEAR_SHIFTS['wacc_shift'])}.
   Commercial quantum utility slips years; funding needs force heavy dilution;
   competitors (superconducting, photonic, neutral-atom) leapfrog trapped ions.

MAJOR STRENGTHS
   + Trapped-ion architecture: high gate fidelity, all-to-all connectivity
   + Distribution via all three major clouds + direct system sales
   + {fmt_money(m['net_cash']) if m['net_cash'] else 'N/A'} net cash cushion{f" (~{m['cash_runway_years']:,.1f} yrs runway at current burn)" if m['cash_runway_years'] else ''}
   + Hyper-growth revenue trajectory ({fmt_pct(m['revenue_growth_hist'].iloc[-1]) if m['revenue_growth_hist'] is not None and len(m['revenue_growth_hist']) else 'N/A'} latest YoY)

MAJOR RISKS
   - Margins far below zero; profitability sits years out
   - Continuous share dilution funds the business ({fmt_pct(ANNUAL_SHARE_DILUTION)}/yr assumed)
   - Technology race vs IBM, Google, Quantinuum, PsiQuantum & neutral-atom players
   - Extreme valuation multiples leave no room for execution slips
   - DCF value is hypersensitive to assumptions (see sensitivity table)

KEY TAKEAWAYS
   * The market is pricing IonQ primarily on long-term optionality, not
     near-term cash flows: venture-style public equity.
   * Position sizing and time horizon matter more than entry precision here.
   * Re-run this model quarterly as new financials land; watch bookings,
     margin trajectory, and share count above all.
""")
    return bull_fv, base_fv, bear_fv

# ==============================================================================
# SECTION 10: MAIN: RUN THE FULL ANALYSIS
# ==============================================================================

def main():
    # ---- 1. Data ---------------------------------------------------------------
    banner("STEP 1: DATA COLLECTION")
    data = collect_company_data(TICKER)
    if data["current_price"] is None or data["revenue_ttm"] is None \
            or data["shares_out"] is None:
        raise SystemExit(
            "\nCould not retrieve the minimum required data (price, revenue, "
            "share count) from Yahoo Finance.\nWait a minute and re-run, "
            "or check your internet connection.")

    m = derive_metrics(data)

    snapshot = pd.DataFrame({
        "Metric": ["Company", "Current price", "Market cap", "Enterprise value",
                   "Revenue (TTM)", "EBITDA (TTM)", "Net income (TTM)",
                   "Free cash flow (TTM)", "Cash", "Debt", "Shares outstanding",
                   "Beta", "EPS (TTM)"],
        "Value": [data["company_name"],
                  f"${data['current_price']:,.2f}",
                  fmt_money(data["market_cap"]),
                  fmt_money(data["enterprise_value"]),
                  fmt_money(data["revenue_ttm"]),
                  fmt_money(data["ebitda_ttm"]),
                  fmt_money(data["net_income_ttm"]),
                  fmt_money(data["fcf_ttm"]),
                  fmt_money(data["total_cash"]),
                  fmt_money(data["total_debt"]),
                  f"{data['shares_out']:,.0f}",
                  f"{data['beta']:,.2f}" if data["beta"] else "N/A",
                  f"${data['trailing_eps']:,.2f}" if data["trailing_eps"] else "N/A"]})
    print("\n" + tabulate(snapshot, headers="keys", tablefmt="rounded_outline",
                          showindex=False))

    # ---- 2. KPI analysis ----------------------------------------------------------
    banner("STEP 2: AUTOMATIC KPI ANALYSIS")
    kpis = analyze_kpis(data, m)
    print("\n" + tabulate(kpis, headers="keys", tablefmt="rounded_grid",
                          showindex=False, maxcolwidths=[24, 26, 12, 46]))

    # ---- 3. DCF ----------------------------------------------------------------------
    banner("STEP 3: DCF VALUATION")
    fair_value, dcf = run_dcf(
        base_revenue=data["revenue_ttm"],
        growth_rates=[REVENUE_GROWTH_Y1, REVENUE_GROWTH_Y2, REVENUE_GROWTH_Y3,
                      REVENUE_GROWTH_Y4, REVENUE_GROWTH_Y5],
        start_margin=m["op_margin_now"],
        target_margin=TARGET_OPERATING_MARGIN,
        wacc=WACC, terminal_growth=TERMINAL_GROWTH, tax_rate=TAX_RATE,
        capex_pct=CAPEX_PCT_REVENUE, dep_pct=DEPRECIATION_PCT_REVENUE,
        nwc_pct=NWC_PCT_OF_REVENUE_CHANGE,
        cash=data["total_cash"], debt=data["total_debt"],
        shares=data["shares_out"], dilution=ANNUAL_SHARE_DILUTION,
        exit_multiple=EXIT_EV_EBITDA_MULTIPLE,
        terminal_method=TERMINAL_METHOD, verbose=True)

    # .apply + Series.map works on every pandas version (applymap was removed)
    fc_display = dcf["forecast"].apply(lambda col: col.map(fmt_money))
    print("\n5-Year Forecast:")
    print(tabulate(fc_display, headers="keys", tablefmt="rounded_grid"))

    price = data["current_price"]
    upside = fair_value / price - 1 if price else np.nan
    mos = (fair_value - price) / fair_value if fair_value and fair_value > 0 else np.nan
    # A margin of safety only exists when price is BELOW intrinsic value;
    # a negative number here means "no safety cushion at all".
    mos_str = fmt_pct(mos) if not np.isnan(mos) and mos > 0 \
        else "None (price above intrinsic value)"

    print(f"""
Valuation bridge ({dcf['terminal_method']} terminal value):
  PV of 5-yr FCF:        {fmt_money(dcf['pv_fcf_sum'])}
  PV of terminal value:  {fmt_money(dcf['pv_terminal'])}
  Enterprise value:      {fmt_money(dcf['enterprise_value'])}
  + Cash - Debt:         {fmt_money((data['total_cash'] or 0) - (data['total_debt'] or 0))}
  Equity value:          {fmt_money(dcf['equity_value'])}
  / Diluted shares:      {dcf['diluted_shares']:,.0f}
  ------------------------------------------
  Intrinsic value/share: ${fair_value:,.2f}
  Current price:         ${price:,.2f}
  Upside/(downside):     {fmt_pct(upside)}
  Margin of safety:      {mos_str}
""")

    # ---- 4. Relative valuation ------------------------------------------------------
    banner("STEP 4: RELATIVE VALUATION vs QUANTUM PEERS")
    comps = relative_valuation(data, PEER_TICKERS)
    print("\n" + tabulate(comps, headers="keys", tablefmt="rounded_grid"))
    print("  N/M = not meaningful (negative earnings/EBITDA/FCF - the norm in "
          "pre-profit quantum).")

    # ---- 5. Sensitivity ----------------------------------------------------------------
    banner("STEP 5: SENSITIVITY ANALYSIS (fair value per share)")
    sens = sensitivity_table(data, m)
    print("\n" + tabulate(sens.round(2), headers="keys", tablefmt="rounded_grid"))
    if TERMINAL_METHOD != "gordon":
        print("  Note: this grid always uses Gordon Growth so the terminal-growth "
              "axis is meaningful;\n  the headline DCF above uses the "
              f"'{TERMINAL_METHOD}' terminal value and will differ.")
    try:                                   # color-coded table in notebook output
        from IPython.display import display
        display(sens.style.background_gradient(cmap="RdYlGn", axis=None)
                .format("${:,.2f}"))
    except Exception:
        pass                               # plain console: heatmap chart covers it

    # ---- 6. Charts -------------------------------------------------------------------------
    banner("STEP 6: CHARTS")
    make_charts(data, m, dcf, sens)

    # ---- 7. Investment summary -----------------------------------------------------------------
    bull_fv, base_fv, bear_fv = investment_summary(data, m, dcf, kpis)

    # ---- 8. Final professional summary ----------------------------------------------------------
    if upside > 0.30:
        rating = "STRONG BUY (per model; see caveats)"
    elif upside > 0.10:
        rating = "BUY"
    elif upside > -0.10:
        rating = "HOLD"
    elif upside > -0.30:
        rating = "SELL"
    else:
        rating = "STRONG SELL (model sees significant overvaluation)"

    banner("FINAL SUMMARY")
    print(f"""
  Current Price:      ${price:,.2f}
  Intrinsic Value:    ${fair_value:,.2f}   (bull ${bull_fv:,.2f} / bear ${bear_fv:,.2f})
  Upside/Downside:    {fmt_pct(upside)}
  Margin of Safety:   {mos_str}
  Investment Rating:  {rating}

  For a pre-profit hyper-growth company, read the DCF as a reasoning
  tool, and weigh the sensitivity table before drawing conclusions.
""")


# Run everything when the script/cell executes.
if __name__ == "__main__":
    main()
