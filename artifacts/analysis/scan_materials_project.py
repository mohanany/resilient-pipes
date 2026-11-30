"""Scan Materials Project for Fe-H system entries relevant to the resilient-pipes mission.

Reads the API key from the approved secrets location (never embedded here).
Outputs raw JSON, CIF structures, and a markdown summary for auditability.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

MISSION_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = MISSION_ROOT / "artifacts" / "data" / "materials_project"
STRUCTURES_DIR = DATA_DIR / "structures"
ANALYSIS_DIR = MISSION_ROOT / "artifacts" / "analysis"
KEY_PATH = Path.home() / ".config" / "devin" / "secrets" / "materials-project-api-key.txt"

SUMMARY_FIELDS = [
    "material_id", "formula_pretty", "chemsys", "elements", "nsites", "nelements",
    "symmetry", "energy_above_hull", "formation_energy_per_atom",
    "is_stable", "deprecated", "theoretical", "density", "volume", "band_gap",
    "is_metal", "is_gap_direct", "total_magnetization", "ordering", "efermi",
    "bulk_modulus", "shear_modulus", "universal_anisotropy", "homogeneous_poisson",
    "energy_per_atom", "equilibrium_reaction_energy_per_atom", "decomposes_to",
    "density_atomic", "total_magnetization_normalized_formula_units", "has_props",
    "structure",
]


def load_key() -> str:
    key = KEY_PATH.read_text().strip()
    if not key:
        raise RuntimeError(f"Empty Materials Project key file at {KEY_PATH}")
    return key


def extract_structure_features(structure):
    """Compute simple geometry features useful for quantum-chemistry scoping."""
    features = {}
    try:
        features["lattice_abc"] = [round(v, 4) for v in structure.lattice.abc]
        features["lattice_angles"] = [round(v, 3) for v in structure.lattice.angles]
        features["density"] = round(float(structure.density), 4)
    except Exception as exc:  # noqa: BLE001
        features["lattice_error"] = str(exc)
    species = {str(site.specie.symbol) for site in structure}
    if "Fe" in species and "H" in species:
        distances = []
        fe_indices = [i for i, site in enumerate(structure) if site.specie.symbol == "Fe"]
        h_indices = [i for i, site in enumerate(structure) if site.specie.symbol == "H"]
        for fe_index in fe_indices:
            for h_index in h_indices:
                if fe_index != h_index:
                    distances.append(structure.get_distance(fe_index, h_index))
        if distances:
            features["min_fe_h_distance"] = round(min(distances), 4)
    return features


def main() -> int:
    try:
        from mp_api.client import MPRester
    except ImportError:
        print("mp-api is not installed in this environment", file=sys.stderr)
        return 2

    key = load_key()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STRUCTURES_DIR.mkdir(parents=True, exist_ok=True)
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    scan_time = datetime.now(timezone.utc).isoformat()
    records = []
    errors = []

    with MPRester(key) as mpr:
        try:
            db_version = mpr.get_database_version()
        except Exception as exc:  # noqa: BLE001
            db_version = f"unavailable: {exc}"
        print("database version:", db_version)

        feh_docs = mpr.materials.summary.search(chemsys="Fe-H", fields=SUMMARY_FIELDS)
        print("Fe-H entries:", len(feh_docs))

        fe_docs = mpr.materials.summary.search(
            material_ids=["mp-13"], fields=SUMMARY_FIELDS
        )
        print("pure Fe reference entries:", len(fe_docs))

        for doc in list(feh_docs) + list(fe_docs):
            dumped = doc.model_dump(mode="json") if hasattr(doc, "model_dump") else dict(doc)
            record = {field: dumped.get(field) for field in SUMMARY_FIELDS if field != "structure"}
            structure_data = dumped.get("structure")
            record["structure_features"] = {}
            if doc.structure is not None:
                record["structure_features"] = extract_structure_features(doc.structure)
                cif_path = STRUCTURES_DIR / f"{record['material_id']}.cif"
                cif_path.write_text(doc.structure.to(fmt="cif"))
                record["cif_file"] = str(cif_path.relative_to(MISSION_ROOT))
            record["has_structure_data"] = structure_data is not None
            records.append(record)

    output = {
        "scan_generated_utc": scan_time,
        "database_version": str(db_version),
        "query": {"chemsys": "Fe-H", "extra_material_ids": ["mp-13"], "fields": SUMMARY_FIELDS},
        "record_count": len(records),
        "errors": errors,
        "records": records,
    }
    json_path = ANALYSIS_DIR / "mp_feh_scan.json"
    json_path.write_text(json.dumps(output, indent=2))

    rows = []
    for record in sorted(records, key=lambda item: (item.get("energy_above_hull") is None, item.get("energy_above_hull") or 0)):
        symmetry = record.get("symmetry") or {}
        spacegroup = symmetry.get("symbol") if isinstance(symmetry, dict) else None
        rows.append({
            "material_id": record.get("material_id"),
            "formula": record.get("formula_pretty"),
            "nsites": record.get("nsites"),
            "crystal_system": (symmetry.get("crystal_system") if isinstance((record.get("symmetry") or {}), dict) else None),
            "spacegroup": spacegroup,
            "e_above_hull_eV": record.get("energy_above_hull"),
            "formation_e_per_atom_eV": record.get("formation_energy_per_atom"),
            "is_stable": record.get("is_stable"),
            "deprecated": record.get("deprecated"),
            "theoretical": record.get("theoretical"),
            "density": record.get("density"),
            "band_gap": record.get("band_gap"),
            "total_magnetization": record.get("total_magnetization"),
            "ordering": record.get("ordering"),
            "min_fe_h_distance": (record.get("structure_features") or {}).get("min_fe_h_distance"),
        })

    lines = [
        "# Materials Project Fe-H scan summary",
        "",
        f"- Scan generated (UTC): {scan_time}",
        f"- Materials Project database version: {db_version}",
        f"- Records: {len(records)}",
        "",
        "| material_id | formula | nsites | crystal system | spacegroup | E above hull (eV) | formation E/atom (eV) | stable | theoretical | deprecated | min Fe-H dist (A) | ordering |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            "| {material_id} | {formula} | {nsites} | {crystal_system} | {spacegroup} | {e_above_hull_eV} | {formation_e_per_atom_eV} | {is_stable} | {theoretical} | {deprecated} | {min_fe_h_distance} | {ordering} |".format(
                **{key: ("" if value is None else value) for key, value in row.items()}
            )
        )
    md_path = ANALYSIS_DIR / "mp_feh_scan_summary.md"
    md_path.write_text("\n".join(lines) + "\n")
    print("wrote", json_path)
    print("wrote", md_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
