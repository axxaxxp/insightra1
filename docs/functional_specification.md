# Functional specification — MVP

## Objective
Prototype AI-enabled finance operations for insurance/reinsurance, focusing on data quality, close controls and management reporting.

## User journey
1. Upload a CSV or use the included synthetic dataset.
2. Validate schema, reporting keys, numeric fields and monthly periods.
3. Review insurance KPIs and budget variances.
4. Investigate control exceptions with source context and recommended actions.
5. Use dashboard summaries for finance review.

## Scope and limitations
- One reporting currency per dataset; FX conversion is out of scope.
- Monthly granularity; one row per entity, period and business line.
- CSV ingestion only in this increment.
- No journal posting, payments or automatic data correction.
- No certified IFRS 17, actuarial or regulatory calculation functionality.
