# FinOps AI dashboard guide

## Portfolio coverage and scenarios
The sample portfolio spans January 2022–November 2026 and includes six entities, six business lines and three regions. Entity profiles intentionally differ: resilient reinsurer, claims-cost pressure, operational turnaround, growth specialist, catastrophe exposed and emerging-market expansion. Revenue growth, claims inflation, cost efficiency, seasonality, loss events and budget attainment should be visible in the KPI trends and entity/business-line filters. All scenario drivers are synthetic.

## Global reporting window

Choose the reporting window in the sidebar using one of three levels:

- **Day:** select exact start and end dates.
- **Month:** select the first and last calendar month.
- **Year:** select the first and last calendar year.

The same selection controls headline KPIs, transaction postings and the eight KPI trend charts, which are displayed directly below the headline cards on the main dashboard. Chart buckets automatically follow the selected level; there is no separate time-aggregation control.

Monthly actuals and budgets retain their source grain. If a day-level window intersects a month, the monthly budget analysis and monthly controls evaluate the complete reporting month. They do not prorate monthly values to days.

## Headline KPI definitions

| KPI | Definition | Interpretation |
|---|---|---|
| Insurance revenue | Sum of posted insurance revenue | Revenue volume in the selected window |
| Claims ratio | Claims incurred / insurance revenue | Claims cost intensity |
| Combined ratio | (Claims incurred + acquisition costs + operating expenses) / insurance revenue | Prototype underwriting cost ratio; definitions vary by reporting basis |
| Underwriting result | Revenue - claims incurred - acquisition costs - operating expenses | Simplified underwriting contribution |
| Gross premiums | Sum of posted gross premiums | Premium production volume |
| Claims paid / incurred | Claims paid / claims incurred | Cash settlement indicator; not reserve adequacy |
| Acquisition ratio | Acquisition costs / insurance revenue | Acquisition cost intensity |
| Operating expense ratio | Operating expenses / insurance revenue | Operating expense intensity |

Ratios are calculated from aggregated numerators and denominators for the selected window. Trend ratios are recalculated for each chart bucket; they are not averages of row-level ratios.

## KPI trend charts

Each headline KPI has an individual trend chart. The chart bucket follows the global filter:
- Day: posting date.
- Month: calendar month.
- Year: calendar year.

Only dates with source transaction postings appear in the trend. The sample dataset uses synthetic posting dates and is intended to demonstrate the model, not reproduce a production ledger calendar.

## Automated finance controls

The Controls & closing tab flags negative monthly financial values for review. It checks insurance revenue, incurred claims, premiums, acquisition costs and operating expenses, using EUR-converted values where available. Actual-versus-budget variances are shown separately in the Budget analysis tab. Controls are read-only and require human review.

## Financial interpretation safeguards

- No daily budget is invented from monthly budget data.
- Partial-month date selections do not prorate monthly actuals or budgets.
- Technical reserves are point-in-time balances; snapshots must not be summed across dates.
- Combined ratio and underwriting result are prototype management definitions and require alignment with the applicable accounting and actuarial basis before production use.
