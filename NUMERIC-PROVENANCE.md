# Numeric provenance policy (operator mandate, 2026-11-30)

Rule: no number or constant may appear in code, analysis, or reports without a
documented basis. Every numeric literal must be traceable to one of:

1. MEASURED — extracted from a cited dataset/paper (file + extraction method in sources.yaml)
2. DERIVED — computed inside the same artifact from documented inputs
3. STANDARD — from a named standard/code with section (e.g., ASME B31.12, BS 7910)
4. ASSUMED — explicitly labeled, justified, and flagged for replacement; never silent

Enforcement: constants in src/ carry provenance strings (ModelParameter) or an inline
comment naming the basis class. Analysis scripts must not contain bare magic numbers.
Reports must not state quantities that are not reproducible from committed artifacts.
