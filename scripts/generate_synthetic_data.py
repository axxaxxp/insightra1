#!/usr/bin/env python3
"""Regenerate the seeded stochastic synthetic insurance finance portfolio."""
import csv
import math
import random
from calendar import monthrange
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "sample" / "relational"
ENTITIES = [
    ("CH_RE", "Reinsurance Entity Alpha AG", "Switzerland", "Europe", "CHF", "Resilient reinsurer", "Mature"),
    ("UK_INS", "UK Synthetic Insurance Ltd", "United Kingdom", "Europe", "GBP", "Claims-cost pressure", "Mature"),
    ("DE_INS", "Germany Synthetic Versicherung GmbH", "Germany", "Europe", "EUR", "Operational turnaround", "Mature"),
    ("FR_INS", "France Synthetic Assurance SA", "France", "Europe", "EUR", "Growth specialist", "Growth"),
    ("US_RE", "North America Reinsurance Inc", "United States", "North America", "USD", "Catastrophe exposed", "Mature"),
    ("SG_RE", "Asia Pacific Reinsurance Pte Ltd", "Singapore", "Asia Pacific", "SGD", "Emerging market expansion", "Growth"),
]
# growth, claims inflation, claims shift, opex shift, acquisition shift, revenue attainment, claims budget ratio, expense budget ratio
PROFILES = [
    (.043, .026, -.015, -.008, -.005, 1.025, 1.015, .985),
    (.032, .052, .035, .018, .012, .972, 1.085, 1.045),
    (.024, .029, .005, .012, .005, .992, .975, .975),
    (.071, .034, -.008, .012, .018, 1.038, 1.025, 1.055),
    (.058, .041, .018, .008, .008, .985, 1.035, 1.025),
    (.086, .046, .012, .026, .028, 1.052, 1.055, 1.065),
]
LINES = [
    ("PROP", "Property", "Non-life", 1.28, .685, .105, .145, 5.7),
    ("LIFE", "Life", "Life", .92, .535, .075, .165, 7.2),
    ("MOTOR", "Motor", "Non-life", 1.03, .665, .125, .155, 4.8),
    ("HEALTH", "Health", "Health", 1.12, .725, .095, .185, 6.1),
    ("CASUALTY", "Casualty", "Non-life", .84, .615, .115, .155, 6.4),
    ("SPECIALTY", "Specialty", "Non-life", .72, .655, .145, .170, 6.8),
]
SCALES, LINE_GROWTH = [1.12, 1.02, .96, .86, 1.31, .74], [.008, .003, .006, .009, .005, .011]
METRICS = [
    ("insurance_revenue", "400100", "Insurance revenue", "C"),
    ("premiums", "400200", "Gross written premiums", "C"),
    ("claims_paid", "500100", "Claims paid", "D"),
    ("claims_incurred", "500200", "Claims incurred", "D"),
    ("acquisition_costs", "600100", "Acquisition costs", "D"),
    ("operating_expenses", "700100", "Operating expenses", "D"),
]
FX = {"CHF": .99, "GBP": 1.16, "EUR": 1.0, "USD": .92, "SGD": .68}


def money(value):
    return math.floor(value + .5)


def write(name, headers, rows):
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)


def main():
    rng = random.Random(20261217)
    periods, rates = [], []
    for i in range(59):
        year, month = 2022 + i // 12, i % 12 + 1
        start, end = date(year, month, 1), date(year, month, monthrange(year, month)[1])
        pid = f"P{year}-{month:02d}"
        periods.append([pid, year, f"Q{(month - 1) // 3 + 1}", month,
                        start.strftime("%d.%m.%Y"), end.strftime("%d.%m.%Y"),
                        "In progress" if i == 58 else "Closed"])
        for j, currency in enumerate(("CHF", "GBP", "EUR", "USD", "SGD")):
            rate = 1.0 if currency == "EUR" else FX[currency] * math.exp(.018 * math.sin(i / 7 + j * .6) + .006 * math.cos(i / 3) + rng.gauss(0, .009))
            rates.append([f"FX-{year}-{month:02d}-{currency}", pid, currency, f"{rate:.5f}", "Synthetic market-reference curve"])

    actuals, budgets, snapshots, transactions = [], [], [], []
    seq = tx_seq = 0
    for ei, entity in enumerate(ENTITIES):
        entity_id, _, _, _, currency, _, _ = entity
        growth, claims_infl, claims_shift, opex_shift, acq_shift, attainment, claim_budget, expense_budget = PROFILES[ei]
        revenue_memory = {line[0]: 1.0 for line in LINES}
        claims_memory = {line[0]: 0.0 for line in LINES}
        expense_memory = {line[0]: 0.0 for line in LINES}
        regime = 0
        for mi in range(59):
            year, month = 2022 + mi // 12, mi % 12 + 1
            if regime == 0 and rng.random() < .10: regime = 1
            elif regime == 1 and rng.random() < .24: regime = 2
            elif regime == 2 and rng.random() < .18: regime = 0
            regime_effect = {0: .0018, 1: -.0065, 2: .0030}[regime]
            macro_shock = rng.gauss(0, .012) + regime_effect
            pid = f"P{year}-{month:02d}"
            month_end = date(year, month, monthrange(year, month)[1])
            for li, line in enumerate(LINES):
                line_id, _, _, line_scale, base_claims, base_acq, base_opex, reserve_multiple = line
                years = mi / 12
                seasonal = 1 + .045 * math.sin(2 * math.pi * (month - 1) / 12 + li * .27)
                cycle = math.exp(.010 * math.sin((mi + 1) * 1.31 + ei * .77 + li * 1.19) + rng.gauss(0, .022))
                trend = (1 + growth) ** years * (1 + LINE_GROWTH[li]) ** years
                revenue_growth = growth / 12 + LINE_GROWTH[li] / 12 + macro_shock + rng.gauss(0, .018)
                revenue_memory[line_id] *= math.exp(revenue_growth)
                revenue = money(1_050_000 * SCALES[ei] * line_scale * trend * seasonal * cycle * revenue_memory[line_id] / max(1.0, (1 + growth) ** years * (1 + LINE_GROWTH[li]) ** years))
                shock = 0.0
                if entity_id == "UK_INS" and line_id == "PROP" and year == 2024 and month in (7, 8, 9): shock = .13
                if entity_id == "US_RE" and line_id in ("PROP", "SPECIALTY") and year == 2024 and month in (9, 10, 11): shock = .17
                if entity_id == "CH_RE" and line_id == "PROP" and year == 2023 and month == 8: shock = .075
                if entity_id == "FR_INS" and line_id == "MOTOR" and year >= 2025: shock = -.018
                claims_memory[line_id] = .72 * claims_memory[line_id] + rng.gauss(0, .018) + (regime == 1) * .012
                claims_ratio = max(.30, base_claims * (1 + claims_infl * years) + claims_shift + shock + claims_memory[line_id] + rng.gauss(0, .012))
                claims = money(revenue * claims_ratio)
                paid = money(claims * min(.98, max(.68, .855 + .018 * math.sin(mi * .41 + ei) + rng.gauss(0, .025))))
                expense_memory[line_id] = .78 * expense_memory[line_id] + rng.gauss(0, .004)
                acquisition = money(revenue * max(.045, base_acq + acq_shift - .0035 * years + expense_memory[line_id]))
                opex_trend = -.004 * years if ei == 2 else (.003 * years if ei == 1 else 0)
                opex = money(revenue * max(.075, base_opex + opex_shift + opex_trend + expense_memory[line_id] + rng.gauss(0, .006)))
                premiums = money(revenue * max(1.01, 1.105 + .018 * math.sin(mi * .24 + li * .8) + rng.gauss(0, .018)))
                reserves = money(claims * max(2.5, reserve_multiple + .18 * math.sin(mi * .16 + ei) + rng.gauss(0, .22)))
                seq += 1
                actual_id = f"ACT-{seq:06d}"
                actuals.append([actual_id, entity_id, pid, line_id, revenue, premiums, paid, claims, acquisition, opex, reserves])
                att = max(.88, attainment + .012 * math.sin(mi * .33 + li * .4) + rng.gauss(0, .035))
                cbr = max(.85, claim_budget + (.05 if shock > 0 else 0) + rng.gauss(0, .025))
                budgets.append([f"BUD-{seq:06d}", entity_id, pid, line_id, money(revenue / att),
                                money(premiums / (att + .004)), money(claims / cbr),
                                money(acquisition / max(.8, expense_budget + rng.gauss(0, .025))),
                                money(opex / max(.8, expense_budget + (.01 if ei == 1 else 0) + rng.gauss(0, .025)))])
                snapshots.append([f"BAL-{seq:06d}", actual_id, entity_id, pid, line_id,
                                  month_end.strftime("%d.%m.%Y"), "technical_reserves", reserves,
                                  currency, "MONTH_END_ACTUALS"])
                values = (revenue, premiums, paid, claims, acquisition, opex)
                for metric_index, (metric, gl, description, dr_cr) in enumerate(METRICS):
                    tx_seq += 1
                    day = (5, 15, 25)[metric_index % 3]
                    posting = date(year, month, day)
                    document = posting - timedelta(days=1)
                    source = "Claims Subledger" if metric_index in (2, 3) else "SAP S/4HANA"
                    status = "In progress" if mi == 58 else "Posted"
                    transactions.append([f"TXN-{tx_seq:07d}", f"JE-{year}{month:02d}-{entity_id}-{line_id}-{metric}",
                        1, entity_id, pid, line_id, actual_id, posting.strftime("%d.%m.%Y"),
                        document.strftime("%d.%m.%Y"), metric, gl, description, dr_cr, values[metric_index],
                        currency, source, status])

    write("entities.csv", ["entity_id", "entity_name", "country", "region", "currency", "portfolio_archetype", "market_maturity"], ENTITIES)
    write("business_lines.csv", ["business_line_id", "business_line_name", "segment"], [list(x[:3]) for x in LINES])
    write("reporting_periods.csv", ["period_id", "fiscal_year", "quarter", "month", "period_start_date", "period_end_date", "close_status"], periods)
    write("fx_rates.csv", ["fx_rate_id", "period_id", "currency", "rate_to_eur", "source"], rates)
    write("actuals.csv", ["actual_id", "entity_id", "period_id", "business_line_id", "insurance_revenue", "premiums", "claims_paid", "claims_incurred", "acquisition_costs", "operating_expenses", "technical_reserves"], actuals)
    write("budgets.csv", ["budget_id", "entity_id", "period_id", "business_line_id", "budget_revenue", "budget_premiums", "budget_claims", "budget_acquisition_costs", "budget_operating_expenses"], budgets)
    write("balance_snapshots.csv", ["snapshot_id", "actual_id", "entity_id", "period_id", "business_line_id", "snapshot_date", "metric", "amount_local", "currency", "source"], snapshots)
    write("transactions.csv", ["transaction_id", "source_document_id", "line_item", "entity_id", "period_id", "business_line_id", "actual_id", "posting_date", "document_date", "financial_metric", "gl_account", "account_description", "dr_cr", "amount_local", "currency", "source_system", "journal_status"], transactions)
    print(f"Generated {len(actuals):,} actuals, {len(budgets):,} budgets, {len(transactions):,} transactions and {len(snapshots):,} reserve snapshots.")


if __name__ == "__main__":
    main()
