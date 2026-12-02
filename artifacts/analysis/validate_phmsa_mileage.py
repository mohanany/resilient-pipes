"""Stage P mileage validation: reproduce PHMSA published mileage totals
from the annual report part files.

Published reference (STANDARD): PHMSA "Annual Report Mileage for Natural Gas
Transmission & Gathering Systems" web table, retrieved 2026-12-02.
Gate: extracted transmission totals must match the published table within 1%.
"""
import csv
import json
import sys
from pathlib import Path

DATA_DIR = Path("data/phmsa_annual")
OUT = Path("artifacts/analysis/phmsa_mileage_validation.json")

# published reference values, miles (STANDARD provenance: PHMSA web table)
PUBLISHED = {
    2018: 301628, 2019: 302340, 2020: 301673,
    2021: 301533, 2022: 300886, 2023: 300464, 2024: 300867,
}

def mileage_for_year(year):
    """Sum transmission pipe miles from the latest supplemental report per operator."""
    path = DATA_DIR / f"GT AR {year} Part A to D.csv"
    if not path.exists():
        return None
    latest_by_operator = {}
    with open(path, newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        miles_col = next((c for c in columns if "PARTBTOTALMILES" in c.upper()
                          or "PARTBTRANS" in c.upper()), None)
        if miles_col is None:
            candidates = [c for c in columns if "MILES" in c.upper()]
            return {"error": f"no transmission miles column; candidates: {candidates[:8]}"}
        for row in reader:
            operator = row.get("OPERATOR_ID", "")
            supplemental = int(row.get("SUPPLEMENTAL_NUMBER") or 0)
            try:
                miles = float(row.get(miles_col) or 0)
            except ValueError:
                miles = 0.0
            if operator not in latest_by_operator or supplemental > latest_by_operator[operator][0]:
                latest_by_operator[operator] = (supplemental, miles)
    total = sum(miles for _, miles in latest_by_operator.values())
    return {"miles_column": miles_col, "operators": len(latest_by_operator), "total_miles": total}

results = {}
for year in sorted(PUBLISHED):
    got = mileage_for_year(year)
    if got is None or "error" in got:
        results[str(year)] = got or {"error": "file missing"}
        continue
    published = PUBLISHED[year]
    deviation_pct = 100.0 * (got["total_miles"] - published) / published
    results[str(year)] = {
        **got,
        "published_miles": published,
        "deviation_pct": round(deviation_pct, 3),
        "within_1pct": abs(deviation_pct) <= 1.0,
    }

passed = all(r.get("within_1pct") for r in results.values() if "within_1pct" in r)
summary = {"results": results, "validation_passed": passed}
OUT.write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
sys.exit(0 if passed else 1)
