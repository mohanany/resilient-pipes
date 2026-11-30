# Resilient Pipes — Hydrogen-Aware Pipeline Integrity

Research project for the qBraid hackathon challenge "Developing more resilient pipes" (partner: GTI).
Goal: not slideware — build the missing **material-state layer** that predicts how hydrogen exposure
degrades fracture resistance and fatigue crack growth of pipeline steels, with quantified uncertainty,
feeding probabilistic fracture mechanics (Sandia HELPR), plus an evidence-bounded assessment of where
quantum computing and quantum sensing can genuinely contribute.

## Status: what is established so far (2026-11-30)

### Verified working infrastructure
- **HELPR 2.1.0** (Sandia probabilistic fracture mechanics, BSD-3) installed and its deterministic
  crack-growth demo reproduced headlessly — see `artifacts/helpr_verify/`.
  Documented reproduction friction: the shipped demo imports `helpr.utilities.helpers`,
  which does not exist in 2.1.0; correct module is `helpr.utilities.unit_conversion`.
- HELPR's fatigue design curves are analytic equations in `crack_growth.py` (ASME B31.12
  code-case curves), directly callable for baseline comparisons — not just tables.

### PHMSA incident data audit (gas transmission/gathering/UNGS 2010-present)
- 2,070 incident rows x 637 columns, datafile as-of 2026-10-30.
- Corrosion failure: 410 rows (19.8%) — 269 internal, 141 external.
- Material failure of pipe/weld: 226 rows, of which 49 environmental-cracking-related.
- Hydrogen-stress-relevant records: **only 5 unique rows** — incident data cannot train a
  hydrogen-service predictor; they are incident-only reports with no exposure denominators.
- Key pipe descriptors (diameter, wall, seam, coating) only ~46% populated.
- Scanner: `artifacts/analysis/scan_phmsa.py` (stdlib-only XLSX parser);
  outputs in `artifacts/analysis/` (compressed CSV committed).

### Materials Project scan (database 2026.09.28)
- 6 Fe-H bulk crystal entries + alpha-Fe reference pulled with structures (CIFs committed).
- **All Fe-H compounds are metastable** (positive energy above hull, decompose toward Fe + H2):
  hydrogen in steel is an interstitial/defect-trapping problem, not a stable-hydride problem.
- FeH rocksalt closest to hull (+0.058 eV/atom, min Fe-H distance 1.90 A) — a DFT reference anchor.
- Scanner: `artifacts/analysis/scan_materials_project.py` (requires `MP_API_KEY`; never committed).

### Material-state laboratory data package (`data/material_state/`)
Machine-readable experimental data extracted from open-access papers, every file sourced and
caveat-tagged in `sources.yaml`:
- Fracture toughness vs hydrogen concentration: 20 specimens (vintage X52, modern X65), Metals 15(1):29 (2025).
- Hydrogen entry flux vs gas impurities, L360/X52-class at 6 MPa H2, Materials 17(9):2157 (2024):
  **350 ppm O2 cuts hydrogen entry 31x** (1.264 -> 0.041 uA/cm2); 35 ppm only 2.2x.
  This impurity axis is entirely absent from current design-curve approaches.
- X70 diffusion/trapping parameters with provenance flags (binding energy and trap density
  are literature assumptions, not fits).

### First mathematical findings
- **Parameter non-identifiability**: Mandal-form degradation law fits converge on the X65 data
  (RMSE 3.9% of K ratio) but bootstrap distributions hit the parameter bounds — the published
  data cannot uniquely calibrate the law. Posterior bands, not point estimates, are the only
  defensible output. Script: `artifacts/analysis/fit_degradation_law.py`.
- **Unit-regime trap documented**: the X70 solubility prefactor (17 wppm/bar^0.5) belongs to the
  electrochemical-charging virtual-fugacity regime; applying it to 60-100 bar gaseous service
  overestimates lattice hydrogen by orders of magnitude. Rule: every uptake parameter carries
  a charging-regime tag.
- Single-number toughness can hide degradation: vintage X52 loses only ~6% in K_IHE while
  crack growth at fixed load more than doubles.

## Project thesis

```
environment (H2%, pressure, impurities)  --[surface uptake layer: competitive H2/O2 adsorption]
        -> lattice H entry flux          --[trapping/diffusion layer: trap types, densities]
        -> crack-tip H concentration     --[degradation law: K(C), da/dN(C) + uncertainty]
        -> probabilistic fracture mechanics (HELPR engine)
        -> integrity decision + sensor-informed updating
```

Current tools (HELPR/ASME) take fracture resistance as a manual input and use pressure-only
design curves. The layers in brackets are what we build. Open questions assigned to evidence:
whether first-principles/quantum chemistry reduces uncertainty in surface-uptake parameters
(strongly correlated iron oxide/sulfide films are where DFT is weakest), and whether quantum
magnetometry materially improves minimum detectable flaw size (the sensitivity analysis decides
how much that matters).

## Repository layout

```
contract.md              mission framing and assumptions
execution-plan.md        staged plan with acceptance gates (being revised toward material-state focus)
literature-map.md        evidence-organized literature notes
evidence-ledger.md       claim-by-claim evidence binding
audit-report.md          adversarial audit of the scoping phase
final-report.md          scoping-phase synthesis
negative-results.md      dead ends preserved (they are evidence)
experiment-record.md     exact computational record
data/material_state/     laboratory calibration data + sources.yaml + DATA_STUDY.md
artifacts/analysis/      scanners, fit scripts, PHMSA/MP outputs
artifacts/helpr_verify/  HELPR reproduction evidence
artifacts/data/materials_project/structures/  CIF structures
```

## Reproduction

```bash
python3 -m venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
python artifacts/helpr_verify/verify_helpr.py
python artifacts/analysis/scan_phmsa.py            # needs the PHMSA zip, see below
python artifacts/analysis/fit_degradation_law.py
```

- PHMSA raw data: download `PHMSA_Pipeline_Safety_Flagged_Incidents.zip` from the official
  PHMSA Pipeline Incident Flagged Files page into `artifacts/data/raw/` and extract.
  Note: direct non-browser HTTP returns 403 in some environments; use a browser.
- Materials Project: set `MP_API_KEY` or place a key at `~/.config/devin/secrets/materials-project-api-key.txt`.

## Explicit non-claims

- No quantum advantage is claimed or implied at this stage.
- No end-to-end validated predictor exists yet; the degradation law is demonstrably
  non-identifiable from current public data alone.
- Electrochemical-charging data are not gaseous-service data; conversion evidence required.
