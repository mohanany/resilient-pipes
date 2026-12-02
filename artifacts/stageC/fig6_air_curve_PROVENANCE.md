# fig6_air_curve.csv — digitized air reference curve, Somerday 2013 Fig 6

## Method (DERIVED from pixels, verified visually)
- Source: j.actamat.2013.07.001.pdf Fig 6, crop fig6_crop.png, axis calibration
  verified against tick positions (see STATUS.md).
- Traced cols 214-344 px (the full extent of the drawn dashed air segment),
  iterative-rejection line fit on 55 px kept: row = -0.4276*col + 1075.9.
- Verification: overlay render inspected — digitized line sits on the dashes
  along the full segment.
- Physical span: dK 5.38-7.21 MPa√m, rate 4.5e-7 to 1.4e-6 mm/cycle.
- Segment log-log slope 3.85 — consistent with a Paris-type air curve exponent
  (plausibility check only, not a fit constraint).

## Declared uncertainty
- Horizontal: +/-0.02 dex in dK (line-fit residual after rejection < 2.5 px).
- Vertical: +/-0.05 dex in rate.
- Systematic: the drawn segment is short; extrapolation beyond dK 5.4-7.2 is
  NOT digitized data and must be labeled extrapolation if used.

## Interpretation note
- Annotation in figure: "air, R = 0.1 and 0.5, f = 10 Hz" — both R ratios share
  this reference line in the figure.
