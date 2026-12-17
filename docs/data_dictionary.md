# Relational data dictionary

All records are synthetic. CSV files are normalized into dimensions, monthly actuals, budgets, exchange rates and transaction-level postings. IDs are stable technical keys.

## Dimensions
- `entities.csv`: `entity_id` (PK), entity_name, country, region, currency (functional currency), portfolio_archetype, market_maturity. Six entities across Europe, North America and Asia Pacific.
- `business_lines.csv`: `business_line_id` (PK), business_line_name, segment. Six lines: Property, Life, Motor, Health, Casualty and Specialty.
- `reporting_periods.csv`: `period_id` (PK, YYYY-MM), fiscal_year, quarter, month, close_status.
- `fx_rates.csv`: `fx_rate_id` (PK), period_id (FK), currency, rate_to_eur, source. The composite business key is period_id + currency. rate_to_eur means EUR per one unit of source currency.

## Facts
- `actuals.csv`: `actual_id` (PK), entity_id (FK), period_id (FK), business_line_id (FK), insurance_revenue, premiums, claims_paid, claims_incurred, acquisition_costs, operating_expenses, technical_reserves.
- `budgets.csv`: `budget_id` (PK), entity_id (FK), period_id (FK), business_line_id (FK), budget_revenue, budget_premiums, budget_claims, budget_acquisition_costs, budget_operating_expenses.

Actuals and budgets have a unique grain of entity_id + period_id + business_line_id. Each fact joins to dimensions through foreign keys. Currency is inherited from the legal entity and converted to EUR using the period-specific FX rate. Values are synthetic and FX rates are illustrative.

- `transactions.csv`: `transaction_id` (PK), source_document_id, line_item, entity_id (FK), period_id (FK), business_line_id (FK), actual_id (FK to actuals), posting_date, document_date (both `dd.mm.yyyy`), financial_metric, gl_account, account_description, dr_cr (D/C), amount_local, currency, source_system, journal_status. Flow postings map to monthly actuals; synthetic movements are dated within the reporting month. Balance-sheet reserves are deliberately excluded from this flow table.
- `balance_snapshots.csv`: `snapshot_id` (PK), actual_id (FK), entity_id, period_id, business_line_id, snapshot_date, metric, amount_local, currency, source. Contains month-end technical-reserve balances. These are point-in-time stocks and must not be summed across dates.

Transactions inherit currency from the entity and are translated using period-specific FX rates. `amount_local` is a positive gross line amount; `dr_cr` identifies debit or credit. Signed amount fields are debit-positive / credit-negative analytical fields, not proof of a balanced general ledger. Daily flow reporting aggregates postings by `posting_date`; budget comparison is available only at monthly reporting-period grain; no daily budget is estimated or prorated. Technical reserves use the latest available month-end snapshot on or before the selected end date, not daily transaction sums.

## Synthetic scenario design
Six entity archetypes and six business lines are modelled over 59 months. The seeded stochastic generator uses Markov market regimes, autocorrelated revenue and severity dynamics, entity / line-specific volatility, seasonal effects, independent claims and expense paths, catastrophe shocks, reserve variation, FX noise and budget forecast error. The seed guarantees reproducibility, not a smooth repeated trend. Generator: `scripts/generate_synthetic_data.py`. These scenarios are illustrative, not empirical market history.

## KPI catalogue
- Claims ratio = claims incurred / insurance revenue.
- Acquisition ratio = acquisition costs / insurance revenue.
- Operating expense ratio = operating expenses / insurance revenue.
- Expense ratio = (acquisition costs + operating expenses) / insurance revenue.
- Combined ratio (prototype) = (claims incurred + acquisition costs + operating expenses) / insurance revenue.
- Underwriting result = insurance revenue - claims incurred - acquisition costs - operating expenses.
- Underwriting margin = underwriting result / insurance revenue.
- Paid-to-incurred ratio = claims paid / claims incurred.
- Reserve-to-incurred ratio = technical reserves / claims incurred (portfolio indicator only, not reserve adequacy).
- Premium-to-revenue ratio = premiums / insurance revenue.
- Revenue / claims budget variance = actual - budget; variance percentage = variance / budget.

Ratios are computed from aggregated amounts where displayed as portfolio-level KPIs. They are undefined for zero denominators. These conventions are not statutory or actuarial definitions.

## Temporal and financial integrity rules
- Actuals and budgets are monthly facts. A date window overlapping a month selects the complete monthly fact; it is not prorated to days.
- Daily actual flows are derived only from dated transaction postings. There is deliberately no daily budget series unless an approved daily budget source is loaded.
- Technical reserves are stock balances at a snapshot date. Select the latest valid snapshot as of the reporting date; never sum snapshots across dates.
- Transaction foreign keys must match the referenced actuals entity, period and business line. Posting dates must fall within the linked reporting period. Transaction totals by actual and metric must reconcile to monthly actuals.
- These controls establish internal consistency for this synthetic prototype. They do not prove source-system completeness, IFRS compliance, actuarial validity or double-entry general-ledger balance.
