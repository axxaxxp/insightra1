# INSIGHTRA
### Insurance & Reinsurance Intelligence Platform

INSIGHTRA is an insurance and reinsurance intelligence platform prototype. It combines relational finance data, deterministic KPIs, budget analysis, data-quality controls and an interactive Streamlit workspace for portfolio performance, technical profitability and forward-looking risk analysis.

> **Project status:** Interactive MVP in active development. Synthetic data only. This is a learning and portfolio project, not a regulated accounting, actuarial or IFRS 17 calculation engine.

## Current capabilities
- Eight linked CSV tables with primary keys, foreign keys and defined fact grain.
- Referential-integrity checks, composite-grain consistency, transaction-to-actual reconciliation, snapshot validation and FX coverage checks.
- Six synthetic legal entities across three regions, six business lines and 59 monthly periods (January 2022–November 2026).
- 2,124 monthly actuals, 2,124 budgets, 12,744 dated postings, 2,124 month-end reserve snapshots and 295 period-currency FX rates.
- Stochastic market-like dynamics: Markov regimes, autocorrelated entity / business-line volatility, independent revenue and claims movements, catastrophe events, reserve variation, FX shocks and budget forecast error.
- Multi-currency actuals, budgets, transactions and balance snapshots consolidated to EUR using illustrative period-specific FX rates.
- Interactive filters for entity, region, business line and reporting period.
- KPI cards with definitions and eight individual date-filtered trend charts directly beneath them; a three-panel black finance workspace: left selection sidebar, central financial cockpit and expandable right-side intelligence panel for forecasting, Monte Carlo, clustering and portfolio insights.
- Claims, expense and combined ratios, underwriting result/margin, claims paid-to-incurred, reserve-to-incurred, premium-to-revenue and budget variances.
- Negative-value finance controls and CSV downloads. Actual-versus-budget variances are analysed in the dedicated budget view.

## Quick start
Requires Python 3.11+.

```bash
pip install -e ".[dev]"
python -m streamlit run app/main.py
```

## Regenerate the synthetic portfolio
The seeded stochastic generator recreates the CSV files under `data/sample/relational/`:

```bash
python scripts/generate_synthetic_data.py
```

## Relational data model
Files are under `data/sample/relational/`:
- `entities.csv`: legal-entity dimension; `entity_id` is PK.
- `business_lines.csv`: business-line dimension; `business_line_id` is PK.
- `reporting_periods.csv`: period dimension; `period_id` is PK.
- `actuals.csv`: actual financial fact; `actual_id` is PK and entity/period/business-line IDs are FKs.
- `budgets.csv`: budget fact; `budget_id` is PK and entity/period/business-line IDs are FKs.
- `fx_rates.csv`: FX dimension/fact; `fx_rate_id` is PK, `period_id` is FK and period + currency is unique.

Actuals and budgets share a unique grain: entity + reporting period + business line. Entity functional currency is translated to EUR using the relevant reporting-period FX rate. All records and rates are synthetic.

## Synthetic portfolio design
- **CH_RE:** resilient underwriting, steady premium growth and a one-off property loss event in 2023.
- **UK_INS:** claims-cost pressure and elevated property losses in summer 2024.
- **DE_INS:** moderate growth and gradual operating-cost efficiency improvements.
- **FR_INS:** faster expansion with higher acquisition and operating costs.
- **US_RE:** catastrophe-exposed portfolio with a property/specialty event in autumn 2024.
- **SG_RE:** emerging-market expansion with higher growth and initial cost pressure.

Market regimes, stochastic monthly returns, autocorrelation, entity / line-specific volatility, severity shocks, independent budget forecast error and FX volatility are built into the source data. These are designed scenarios, not historical observations or forecasts.

## KPI definitions
- Claims ratio = claims incurred / insurance revenue.
- Acquisition ratio = acquisition costs / insurance revenue.
- Operating expense ratio = operating expenses / insurance revenue.
- Expense ratio = (acquisition costs + operating expenses) / insurance revenue.
- Combined ratio (prototype) = (claims incurred + acquisition costs + operating expenses) / insurance revenue.
- Underwriting result = insurance revenue - claims incurred - acquisition costs - operating expenses.
- Underwriting margin = underwriting result / insurance revenue.
- Paid-to-incurred ratio = claims paid / claims incurred.
- Reserve-to-incurred ratio = technical reserves / claims incurred (not a reserve adequacy measure).
- Premium-to-revenue ratio = premiums / insurance revenue.
- Budget variances = actual - budget; variance % = variance / budget.

These are simplified portfolio-analysis conventions, not universal statutory or actuarial definitions. Consolidated monetary values are EUR; ratios are calculated from aggregated converted amounts.

## Governance
- Financial calculations are deterministic Python functions, not LLM outputs.
- AI is intended to explain tool-derived results, not invent or alter figures.
- No automatic journal postings, payment execution or source-data mutation.
- Human review is required before acting on any exception or recommendation.
- Keep API keys in environment variables; never commit `.env`.
- Use synthetic or properly anonymised data only.

## Roadmap
1. [x] Repository foundation, initial sample data, validation and KPI engine.
2. [x] Relational synthetic data model, multi-currency conversion, interactive dashboard and KPI expansion.
3. [ ] SQLite persistence and audit trail.
4. [ ] OpenAI function calling with read-only finance tools.
5. [ ] Closing workflow, role-based review and exception lifecycle.
6. [ ] Expanded tests, CI and deployment hardening.

## Disclaimer
INSIGHTRA is a prototype for educational and demonstration purposes. It does not provide accounting, actuarial, legal, tax or investment advice and is not certified for IFRS 17 or regulatory reporting.


## Transaction-level data

The relational sample includes `transactions.csv` with synthetic posting-level rows linked to `actuals.csv` through `actual_id` and to entity, reporting-period and business-line dimensions through foreign keys. Posting and document dates use `dd.mm.yyyy`. The Streamlit Transaction explorer supports posting-date and document-date ranges, financial measure and source-system filters, daily posting charts, debit/credit views and CSV export. These are illustrative subledger-style records, not a balanced statutory general ledger.


## Daily reporting and temporal semantics

The dashboard separates flows, monthly plans and point-in-time balances:
- Daily actual flows are aggregated from `transactions.csv` by exact posting date.
- Actuals and budgets remain monthly facts. A partial-month date selection does not prorate monthly values. The dashboard therefore offers no daily budget comparison and creates no artificial daily allocation.
- `balance_snapshots.csv` stores month-end technical-reserve balances. The dashboard selects the latest snapshot on or before the selected end date and never sums balances across dates.
- Transaction postings reconcile to monthly actuals by actual ID and financial metric. Budget comparison is performed only at monthly grain.
