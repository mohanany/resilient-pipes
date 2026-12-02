# Stage C status — partial infrastructure, digitization not complete (2026-12-02)

## Done and verified
- Figure 6 located and cropped at high resolution: fig6_crop.png (1588x1455 px).
- Axis calibration DERIVED and verified analytically against tick positions:
    dK = 5 * 10**((col - 184) / 981.0)  MPa sqrt(m)
    rate = 10**(-1 - (row - 401) / 109.0)  mm/cycle
  plot box: cols 184-1165, rows 401-1055. Verified: predicted pixel of dK=10 label
  matches observed within 3 px.
- Continuous-curve tracing script drafted: digitize_fig6.py (continuity tracking
  with slope prediction). First run produced 0 points — start coordinates wrong;
  pixel probing shows overlapping structures (persistent horizontal feature at
  rows 453-455 across all columns, identity not yet resolved: converged branch
  fragment vs in-plot text).

## Honest blockers
- Dense overlapping open markers + dashed lines make automated separation hard;
  each iteration needs visual verification. Estimated 2-4 more iterations needed.
- Marker-type series separation (circles/triangles/squares per O2 level) not attempted.

## What is NOT blocked
- Stage D core acceptance already passed on the paper's OWN numerical Table A1 —
  digitization is enhancement for curve-level validation, not a gate.

## Next session entry point
1. Resolve rows 453-455 feature identity by viewing the crop region directly.
2. Trace in order: (a) converged branch (easiest, isolated at high rate),
   (b) air dashed curve lower-left, (c) solid H2 curve.
3. Read onset points per series visually with calibrated grid; declare uncertainty
   +/-0.05 dex horizontal.
