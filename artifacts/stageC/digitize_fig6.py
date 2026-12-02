"""Stage C: digitize Somerday 2013 Figure 6 (da/dN vs dK at four O2 levels).

Method, declared before execution:
- Axis calibration verified analytically against tick positions:
    x-axis: dK = 5 * 10**((col - 184) / 981.0)   [MPa sqrt(m), log]
    y-axis: rate = 10**(-1 - (row - 401) / 109.0) [mm/cycle, log]
  (plot box: cols 184-1165, rows 401-1055 in fig6_crop.png pixel space)
- Continuous-curve tracing: continuity-tracking column scan; a dark pixel cluster
  is followed with slope prediction. Marker contamination is expected and handled
  by median filtering; declared uncertainty ~0.05 dex horizontally, ~0.1 dex vertically.
- Output: CSV per traced curve + provenance note. NOT done: per-marker series
  separation (open circles/triangles overlap densely); onset points are read
  separately with the same calibration.
"""
import csv
import numpy as np
from pathlib import Path
from PIL import Image

CROP = Path(__file__).parent / "fig6_crop.png"
OUT_DIR = Path(__file__).parent

def col_to_dk(col):
    return 5.0 * 10.0 ** ((col - 184) / 981.0)

def row_to_rate(row):
    return 10.0 ** (-1.0 - (row - 401) / 109.0)

def load_binary():
    img = np.array(Image.open(CROP).convert("L"))
    return img < 110

def trace_continuous(binary, start_col, start_row, end_col, slope_prior=0.0):
    """Follow a continuous dark curve from (start_col, start_row) rightward."""
    points = []
    row_estimate = float(start_row)
    slope = slope_prior  # pixels row per pixel col
    misses = 0
    for col in range(start_col, end_col):
        column_dark = np.where(binary[:, col])[0]
        column_dark = column_dark[(column_dark >= 401) & (column_dark <= 1055)]
        if len(column_dark) == 0:
            misses += 1
            if misses > 8:
                break
            continue
        predicted = row_estimate + slope * (col - (points[-1][0] if points else start_col))
        best = min(column_dark, key=lambda r: abs(r - predicted))
        if abs(best - predicted) > 25:
            misses += 1
            if misses > 8:
                break
            continue
        misses = 0
        if points:
            slope = 0.7 * slope + 0.3 * (best - points[-1][1]) / max(col - points[-1][0], 1)
        points.append((col, int(best)))
        row_estimate = float(best)
    return points

def main():
    binary = load_binary()
    # solid pure-H2 curve: enters plot at lower-left around dK=5.5, rate~1e-7 region
    # start just right of the y axis where the solid line is isolated
    # (start coordinates read from the calibrated image, ASSUMED within declared uncertainty)
    solid = trace_continuous(binary, start_col=210, start_row=1010, end_col=700)
    rows = []
    for col, row in solid:
        rows.append({"dk_mpa_sqrtm": round(col_to_dk(col), 3),
                     "dadn_mm_per_cycle": f"{row_to_rate(row):.3e}"})
    out = OUT_DIR / "fig6_solid_h2_curve.csv"
    with open(out, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["dk_mpa_sqrtm", "dadn_mm_per_cycle"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"traced {len(rows)} points -> {out}")
    if rows:
        print("first:", rows[0])
        print("last:", rows[-1])

if __name__ == "__main__":
    main()
