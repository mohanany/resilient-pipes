# Stage K — corrosion baseline evidence sheet (started 2026-12-02)

## Classical ML prediction uncertainty (STANDARD: Coelho et al. 2022, npj Materials
## Degradation 8, DOI 10.1038/s41529-022-00218-4 — open access, full text archived here)

- Corrosion ML models across topics: training errors "mostly below 30%" MAPE
  (atmospheric, marine, pipeline corrosion).
- Best case found: ANN crack-growth-rate model for 304 SS — testing MAPE 5.60%.
- Pipeline corrosion specifically: system-oriented models required (geometry +
  operating pressures improve fit).
- Critical verbatim caution: "a large degree of uncertainty is associated with
  the prediction of the damage evolution."
- Implication for Stage E: classical corrosion prediction uncertainty is of order
  tens of percent on damage evolution — this is the corrosion-side baseline
  against which hydrogen-side uncertainty (z_pass sensitivity) must be compared
  on the same engineering output scale.

## PHMSA incident-derived corrosion rates (STANDARD: computed this session)

- Gas transmission corrosion incidents 2018-2024: 0.033-0.103 per 1000 mile-years
  (significant-only: 0.03-0.08). Source: artifacts/analysis/phmsa_corrosion_rates.json
- 410 corrosion-failure incidents in the 2010-present flagged file; internal 269
  vs external 141 (CAUSE_DETAILS split).

## Not yet done (next session entry points)

1. Physics chain: corrosion mechanisms for buried/coated steel pipe (external
   corrosion under disbonded coating, cathodic protection interactions) — needs
   a corrosion-science primary reference, not ML review.
2. Deterministic rate models used in industry (e.g., defect growth mm/year
   distributions from inline inspection) — candidate sources: NACE/AMPP literature,
   POF/ROSEN publications, PHMSA-commissioned studies.
3. Bauer et al. 2020 quantum computing review — relevance to corrosion chemistry
   simulation scope (already know from Nguyen: direct QPE is far-term).
4. Stage K acceptance gate definition.
