# Architecture

## Current interactive MVP
- **Presentation:** Streamlit black finance workspace with a left selection sidebar, central financial cockpit and expandable permanent right-side Intelligence panel. Core financial views remain in the central area; prediction and scenario tools are not tabs.
- **Data ingestion:** six normalized CSV tables loaded by `src/finops/data/relational.py`.
- **Data quality:** primary-key uniqueness, foreign-key integrity, fact grain, FX uniqueness and numeric checks.
- **Finance domain:** deterministic KPI calculations in EUR after period-specific currency translation.
- **Controls:** configurable budget variance threshold and read-only exception detection.
- **Data:** six-entity, six-business-line, multi-currency synthetic insurance portfolio with 59 monthly periods (January 2022–November 2026).

## Relational model
```text
entities (1) --------< actuals >-------- (1) business_lines
    |                     |
    |                     v
    +---------------- reporting_periods
    |                     |
    +----------------< budgets
                          |
reporting_periods (1) ---< fx_rates (period_id + currency)
```
Actuals and budgets share a unique entity-period-business-line grain. Entity functional currency joins to the period FX table for EUR consolidation.

## Synthetic scenario generator
`scripts/generate_synthetic_data.py` deterministically generates 2,124 actuals, 2,124 budgets, 12,744 dated transaction postings, 2,124 reserve snapshots and 295 period-currency FX rates. It models stochastic Markov regimes, autocorrelated and differentiated entity / line dynamics, severity and expense shocks, seasonality, catastrophe events, reserve volatility, independent budget forecast error and FX noise. All patterns are explicit and reproducible, not observed market data.

## Design principles
1. Financial calculations are deterministic Python functions, not LLM outputs.
2. AI tools should be read-only and grounded in calculated results.
3. Exceptions require human investigation and approval.
4. Source rows, dimensions and currency translation remain traceable.
5. Never commit secrets or real policyholder/customer data.

## Next increments
SQLite persistence, audit events, exception lifecycle, role-based review, read-only AI function calling, and CI hardening.
