#!/usr/bin/env python3
"""Scan the PHMSA gas transmission/gathering/UNGS incident workbook.

The script uses only the Python standard library so the scan remains reproducible
in the workspace environment without adding an Excel dependency.
"""

from __future__ import annotations

import csv
import json
import re
import statistics
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zipfile import ZipFile

MISSION_DIR = Path(__file__).resolve().parents[2]
WORKBOOK_PATH = MISSION_DIR / "artifacts/data/extracted/gtggungs2010toPresent.xlsx"
OUTPUT_DIR = MISSION_DIR / "artifacts/analysis"
FULL_CSV_PATH = OUTPUT_DIR / "phmsa_gtggungs_2010_present.csv"
SUMMARY_JSON_PATH = OUTPUT_DIR / "phmsa_scan_summary.json"
SUMMARY_MARKDOWN_PATH = OUTPUT_DIR / "phmsa_scan_summary.md"

SPREADSHEET_NAMESPACE = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def column_index(cell_reference: str) -> int:
    """Return the zero-based column index encoded in an Excel cell reference."""
    letters = "".join(character for character in cell_reference if character.isalpha())
    index = 0
    for letter in letters:
        index = index * 26 + ord(letter.upper()) - ord("A") + 1
    return index - 1


def load_shared_strings(workbook: ZipFile) -> list[str]:
    """Load shared strings, including strings split across rich-text runs."""
    root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
    return [
        "".join(text_node.text or "" for text_node in item.findall(".//main:t", SPREADSHEET_NAMESPACE))
        for item in root.findall("main:si", SPREADSHEET_NAMESPACE)
    ]


def iter_sheet_rows(workbook: ZipFile, sheet_path: str) -> list[list[str]]:
    """Read one worksheet into a list of row lists."""
    shared_strings = load_shared_strings(workbook)
    root = ET.fromstring(workbook.read(sheet_path))
    rows = []
    for row_element in root.findall(".//main:sheetData/main:row", SPREADSHEET_NAMESPACE):
        row_values = []
        for cell in row_element.findall("main:c", SPREADSHEET_NAMESPACE):
            target_index = column_index(cell.attrib.get("r", "A1"))
            while len(row_values) <= target_index:
                row_values.append("")

            cell_type = cell.attrib.get("t")
            value_node = cell.find("main:v", SPREADSHEET_NAMESPACE)
            inline_node = cell.find("main:is", SPREADSHEET_NAMESPACE)
            if cell_type == "s" and value_node is not None:
                value = shared_strings[int(value_node.text)]
            elif cell_type == "inlineStr" and inline_node is not None:
                value = "".join(
                    text_node.text or "" for text_node in inline_node.findall(".//main:t", SPREADSHEET_NAMESPACE)
                )
            elif value_node is not None:
                value = value_node.text or ""
            else:
                value = ""
            row_values[target_index] = value.strip() if isinstance(value, str) else value
        rows.append(row_values)
    return rows


def records_from_rows(rows: list[list[str]]) -> tuple[list[str], list[dict[str, str]]]:
    """Convert worksheet rows to dictionaries using the first row as the header."""
    header = rows[0]
    records = []
    for row in rows[1:]:
        padded_row = row + [""] * max(0, len(header) - len(row))
        records.append(dict(zip(header, padded_row[: len(header)])))
    return header, records


def parse_number(value: str) -> float | None:
    """Parse a numeric spreadsheet value, returning None for blanks and text."""
    if value is None:
        return None
    cleaned_value = str(value).strip().replace(",", "")
    if not cleaned_value:
        return None
    try:
        return float(cleaned_value)
    except ValueError:
        return None


def counter_dict(records: list[dict[str, str]], field: str, limit: int | None = None) -> dict[str, int]:
    """Count values in one field while preserving blankness explicitly."""
    counter = Counter(record.get(field, "") or "<blank>" for record in records)
    items = counter.most_common(limit)
    return dict(items)


def rate(numerator: int, denominator: int) -> float | None:
    """Return a rounded ratio or None when the denominator is zero."""
    if denominator == 0:
        return None
    return round(numerator / denominator, 4)


def numeric_summary(records: list[dict[str, str]], field: str) -> dict[str, float | int | None]:
    """Summarize numeric values in a field."""
    values = [parse_number(record.get(field, "")) for record in records]
    values = [value for value in values if value is not None]
    if not values:
        return {"count": 0, "min": None, "median": None, "mean": None, "max": None}
    return {
        "count": len(values),
        "min": round(min(values), 4),
        "median": round(statistics.median(values), 4),
        "mean": round(statistics.fmean(values), 4),
        "max": round(max(values), 4),
    }


def valid_years(records: list[dict[str, str]], field: str) -> list[int]:
    """Extract plausible years from a text-valued year field."""
    years = []
    for record in records:
        value = parse_number(record.get(field, ""))
        if value is not None and 1900 <= value <= 2026:
            years.append(int(value))
    return years


def incident_ages(records: list[dict[str, str]], year_field: str) -> list[int]:
    """Compute incident ages from a manufacture/installation year field."""
    ages = []
    for record in records:
        incident_year = parse_number(record.get("IYEAR", ""))
        reference_year = parse_number(record.get(year_field, ""))
        if incident_year is None or reference_year is None:
            continue
        age = int(incident_year - reference_year)
        if 0 <= age <= 120:
            ages.append(age)
    return ages


def integer_summary(values: list[int]) -> dict[str, float | int | None]:
    """Summarize integer values."""
    if not values:
        return {"count": 0, "min": None, "median": None, "mean": None, "max": None}
    return {
        "count": len(values),
        "min": min(values),
        "median": statistics.median(values),
        "mean": round(statistics.fmean(values), 2),
        "max": max(values),
    }


def excel_serial_to_iso(value: str) -> str | None:
    """Convert an Excel date-time serial number to an ISO timestamp."""
    serial_number = parse_number(value)
    if serial_number is None:
        return None
    timestamp = datetime(1899, 12, 30) + timedelta(days=serial_number)
    return timestamp.replace(tzinfo=timezone.utc).isoformat()


def field_availability(records: list[dict[str, str]], fields: list[str]) -> dict[str, dict[str, float | int | None]]:
    """Measure nonblank availability for selected fields."""
    availability = {}
    for field in fields:
        nonblank_count = sum(1 for record in records if record.get(field, ""))
        availability[field] = {
            "nonblank_count": nonblank_count,
            "nonblank_fraction": rate(nonblank_count, len(records)),
        }
    return availability


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with ZipFile(WORKBOOK_PATH) as workbook:
        field_rows = iter_sheet_rows(workbook, "xl/worksheets/sheet1.xml")
        data_rows = iter_sheet_rows(workbook, "xl/worksheets/sheet2.xml")

    header, records = records_from_rows(data_rows)
    field_dictionary = field_rows[2:]

    with FULL_CSV_PATH.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=header)
        writer.writeheader()
        writer.writerows(records)

    corrosion_records = [record for record in records if record.get("CAUSE") == "CORROSION FAILURE"]
    material_records = [record for record in records if record.get("CAUSE") == "MATERIAL FAILURE OF PIPE OR WELD"]
    hydrogen_records = [
        record
        for record in records
        if record.get("PWF_ENV_HYDROGEN_STRESS_IND") == "YES"
        or record.get("STRESS_SUBTYPE") == "HYDROGEN STRESS CRACKING"
    ]

    key_fields = [
        "SYSTEM_TYPE",
        "IYEAR",
        "SIGNIFICANT",
        "SERIOUS",
        "PIPE_DIAMETER",
        "PIPE_WALL_THICKNESS",
        "PIPE_SEAM_TYPE",
        "PIPE_COATING_TYPE",
        "INSTALLATION_YEAR",
        "MANUFACTURED_YEAR",
        "MATERIAL_INVOLVED",
        "ACCIDENT_PSIG",
        "MOP_PSIG",
        "CAUSE",
        "CAUSE_DETAILS",
        "MAP_EIGHT_CAUSE",
        "MAP_EIGHT_SUBCAUSE",
        "INTERNAL_EXTERNAL",
        "UNDER_CATHODIC_PROTECTION_IND",
        "CORROSION_INHIBITORS",
        "CORROSION_COUPONS",
        "PWF_ENV_HYDROGEN_STRESS_IND",
        "STRESS_SUBTYPE",
    ]

    yearly_cause_counts = {}
    for year in sorted({record.get("IYEAR", "") for record in records if record.get("IYEAR", "")}):
        year_records = [record for record in records if record.get("IYEAR") == year]
        yearly_cause_counts[year] = {
            "total": len(year_records),
            "corrosion_failure": sum(1 for record in year_records if record.get("CAUSE") == "CORROSION FAILURE"),
            "material_failure_pipe_or_weld": sum(
                1 for record in year_records if record.get("CAUSE") == "MATERIAL FAILURE OF PIPE OR WELD"
            ),
        }

    hydrogen_report_numbers = sorted({record.get("REPORT_NUMBER", "") for record in hydrogen_records})
    hydrogen_details = [
        {
            "report_number": record.get("REPORT_NUMBER"),
            "iyear": record.get("IYEAR"),
            "system_type": record.get("SYSTEM_TYPE"),
            "significant": record.get("SIGNIFICANT"),
            "serious": record.get("SERIOUS"),
            "cause_details": record.get("CAUSE_DETAILS"),
            "stress_subtype": record.get("STRESS_SUBTYPE"),
            "pwf_env_hydrogen_stress_ind": record.get("PWF_ENV_HYDROGEN_STRESS_IND"),
            "material_involved": record.get("MATERIAL_INVOLVED"),
            "installation_year": record.get("INSTALLATION_YEAR"),
            "manufactured_year": record.get("MANUFACTURED_YEAR"),
        }
        for record in hydrogen_records
    ]

    summary = {
        "metadata": {
            "workbook": str(WORKBOOK_PATH),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "datafile_as_of_excel_serial": records[0].get("DATAFILE_AS_OF") if records else None,
            "datafile_as_of_iso": excel_serial_to_iso(records[0].get("DATAFILE_AS_OF", "")) if records else None,
            "source_note": "PHMSA Pipeline Safety Flagged Incidents ZIP, gas transmission/gas gathering/UNGS 2010-present workbook.",
        },
        "shape": {
            "incident_rows": len(records),
            "columns": len(header),
            "field_dictionary_rows": len(field_dictionary),
        },
        "top_level_counts": {
            "system_type": counter_dict(records, "SYSTEM_TYPE"),
            "significant": counter_dict(records, "SIGNIFICANT"),
            "serious": counter_dict(records, "SERIOUS"),
            "cause": counter_dict(records, "CAUSE"),
            "cause_details_top20": counter_dict(records, "CAUSE_DETAILS", limit=20),
            "map_eight_cause": counter_dict(records, "MAP_EIGHT_CAUSE"),
            "map_eight_subcause_top20": counter_dict(records, "MAP_EIGHT_SUBCAUSE", limit=20),
        },
        "fractions": {
            "corrosion_failure_of_all": rate(len(corrosion_records), len(records)),
            "material_failure_pipe_or_weld_of_all": rate(len(material_records), len(records)),
            "significant_of_all": rate(sum(1 for record in records if record.get("SIGNIFICANT") == "YES"), len(records)),
            "serious_of_all": rate(sum(1 for record in records if record.get("SERIOUS") == "YES"), len(records)),
            "corrosion_significant": rate(
                sum(1 for record in corrosion_records if record.get("SIGNIFICANT") == "YES"), len(corrosion_records)
            ),
            "material_significant": rate(
                sum(1 for record in material_records if record.get("SIGNIFICANT") == "YES"), len(material_records)
            ),
        },
        "yearly_cause_counts": yearly_cause_counts,
        "field_availability": field_availability(records, key_fields),
        "corrosion_detail": {
            "rows": len(corrosion_records),
            "internal_external": counter_dict(corrosion_records, "INTERNAL_EXTERNAL"),
            "under_cathodic_protection": counter_dict(corrosion_records, "UNDER_CATHODIC_PROTECTION_IND"),
            "shielding_evident": counter_dict(corrosion_records, "SHIELDING_EVIDENT"),
            "externally_coated": counter_dict(corrosion_records, "EXTERNALLY_COATED"),
            "corrosion_inhibitors": counter_dict(corrosion_records, "CORROSION_INHIBITORS"),
            "corrosion_lining": counter_dict(corrosion_records, "CORROSION_LINING"),
            "corrosion_coupons": counter_dict(corrosion_records, "CORROSION_COUPONS"),
            "pipe_coating_type_top12": counter_dict(corrosion_records, "PIPE_COATING_TYPE", limit=12),
            "pipe_seam_type_top12": counter_dict(corrosion_records, "PIPE_SEAM_TYPE", limit=12),
        },
        "material_detail": {
            "rows": len(material_records),
            "cause_details": counter_dict(material_records, "CAUSE_DETAILS"),
            "mechanical_stress": counter_dict(material_records, "MECHANICAL_STRESS"),
            "stress_subtype": counter_dict(material_records, "STRESS_SUBTYPE"),
            "pwf_env_hydrogen_stress": counter_dict(material_records, "PWF_ENV_HYDROGEN_STRESS_IND"),
            "pipe_seam_type_top12": counter_dict(material_records, "PIPE_SEAM_TYPE", limit=12),
        },
        "hydrogen_relevant_records": {
            "count_unique_rows": len(hydrogen_records),
            "report_numbers": hydrogen_report_numbers,
            "details": hydrogen_details,
        },
        "numeric_profiles": {
            "pipe_diameter_all": numeric_summary(records, "PIPE_DIAMETER"),
            "pipe_diameter_corrosion": numeric_summary(corrosion_records, "PIPE_DIAMETER"),
            "accident_psig_all": numeric_summary(records, "ACCIDENT_PSIG"),
            "mop_psig_all": numeric_summary(records, "MOP_PSIG"),
            "total_cost_current_all": numeric_summary(records, "TOTAL_COST_CURRENT"),
            "installation_age_all": integer_summary(incident_ages(records, "INSTALLATION_YEAR")),
            "manufactured_age_all": integer_summary(incident_ages(records, "MANUFACTURED_YEAR")),
            "installation_age_corrosion": integer_summary(incident_ages(corrosion_records, "INSTALLATION_YEAR")),
            "manufactured_age_corrosion": integer_summary(incident_ages(corrosion_records, "MANUFACTURED_YEAR")),
        },
    }

    SUMMARY_JSON_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")

    markdown_lines = [
        "# PHMSA incident scan summary",
        "",
        f"- Rows: {len(records)} incidents; columns: {len(header)}.",
        f"- Datafile as-of: {summary['metadata']['datafile_as_of_iso']}.",
        f"- Corrosion failures: {len(corrosion_records)} ({summary['fractions']['corrosion_failure_of_all']:.1%} of rows).",
        f"- Material failure of pipe or weld: {len(material_records)} ({summary['fractions']['material_failure_pipe_or_weld_of_all']:.1%} of rows).",
        f"- Hydrogen-stress relevant rows: {len(hydrogen_records)} unique rows.",
        f"- Significant incidents: {summary['fractions']['significant_of_all']:.1%} of all rows; corrosion significant fraction: {summary['fractions']['corrosion_significant']:.1%}.",
        "",
        "## Main caution",
        "This workbook contains incident reports only. It does not contain non-incident pipeline segments or mileage exposure, so it cannot by itself train a calibrated incident-risk classifier. Annual-report mileage/operator data are required for denominators and exposure normalization.",
        "",
        f"Machine-readable summary: `{SUMMARY_JSON_PATH.name}`; full CSV extraction: `{FULL_CSV_PATH.name}`.",
    ]
    SUMMARY_MARKDOWN_PATH.write_text("\n".join(markdown_lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "rows": len(records),
        "columns": len(header),
        "corrosion_rows": len(corrosion_records),
        "material_rows": len(material_records),
        "hydrogen_relevant_rows": len(hydrogen_records),
        "summary_json": str(SUMMARY_JSON_PATH),
        "summary_markdown": str(SUMMARY_MARKDOWN_PATH),
        "full_csv": str(FULL_CSV_PATH),
    }, indent=2))


if __name__ == "__main__":
    main()
