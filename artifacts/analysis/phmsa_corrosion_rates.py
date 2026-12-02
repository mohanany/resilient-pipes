"""Stage P: exposure-normalized corrosion incident rates for gas transmission pipelines.

Method, declared before execution:
- Numerator: incidents in the PHMSA gas transmission+gathering+UNGS flagged file with
  CAUSE containing 'corrosion'.
- Denominator: transmission miles per year from validated annual reports
  (validated against PHMSA published table within ~0.5% for 2022-2024).
- Rate: corrosion incidents per 1000 mile-years, per calendar year.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

OUT = Path("artifacts/analysis/phmsa_corrosion_rates.json")

def load_exposure():
    exposure = {}
    for year in range(2018, 2025):
        path = Path(f"data/phmsa_annual/GT AR {year} Part A to D.csv")
        if not path.exists():
            continue
        latest = {}
        with open(path, newline="", encoding="utf-8", errors="replace") as handle:
            for row in csv.DictReader(handle):
                operator = row.get("OPERATOR_ID", "")
                supplemental = int(row.get("SUPPLEMENTAL_NUMBER") or 0)
                def num(field):
                    try:
                        return float(row.get(field) or 0)
                    except ValueError:
                        return 0.0
                if operator not in latest or supplemental > latest[operator][0]:
                    latest[operator] = (supplemental, num("PARTDTOTALMILES"), num("PARTDGTOTAL"))
        total = sum(m for _, m, _ in latest.values())
        gathering = sum(g for _, _, g in latest.values())
        exposure[year] = {"total_miles": total, "gathering_miles": gathering,
                          "transmission_miles": total - gathering}
    return exposure

def load_corrosion_incidents():
    path = Path("artifacts/analysis/phmsa_gtggungs_2010_present.csv")
    per_year = defaultdict(int)
    per_year_significant = defaultdict(int)
    total_rows = 0
    with open(path, newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        cause_col = next((c for c in reader.fieldnames if c.upper() == "CAUSE"), None)
        date_col = next((c for c in reader.fieldnames if c.upper() == "IYEAR"), None)
        sig_col = next((c for c in reader.fieldnames if c.upper() == "SIGNIFICANT"), None)
        for row in reader:
            total_rows += 1
            cause = (row.get(cause_col) or "").lower()
            if "corrosion" not in cause:
                continue
            try:
                year = int(float(row.get(date_col) or 0))
            except (ValueError, IndexError):
                continue
            per_year[year] += 1
            if sig_col and (row.get(sig_col) or "").strip().upper() == "YES":
                per_year_significant[year] += 1
    return per_year, per_year_significant, total_rows

exposure = load_exposure()
incidents, incidents_sig, total_rows = load_corrosion_incidents()

rates = {}
for year in sorted(exposure):
    miles_t = exposure[year]["transmission_miles"]
    count = incidents.get(year, 0)
    count_sig = incidents_sig.get(year, 0)
    rates[str(year)] = {
        "transmission_miles": round(miles_t, 0),
        "corrosion_incidents": count,
        "significant_corrosion_incidents": count_sig,
        "rate_per_1000_mile_years": round(1000.0 * count / miles_t, 4) if miles_t else None,
        "significant_rate_per_1000_mile_years": round(1000.0 * count_sig / miles_t, 4) if miles_t else None,
    }

summary = {
    "incident_rows_scanned": total_rows,
    "rates": rates,
    "caveats": [
        "incident file covers transmission+gathering+UNGS; denominator is transmission-only mileage",
        "pre-2022 gathering mileage under-reported; transmission series is the consistent baseline",
        "annual report supplements filed after the snapshot cause small mileage deviations",
    ],
}
OUT.write_text(json.dumps(summary, indent=2))
print(json.dumps(rates, indent=2))
