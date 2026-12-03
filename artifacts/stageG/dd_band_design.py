"""Quantum sensor protocol analysis — EXACT analytical filter functions, executed.

History of this file (all documented in negative-results.md):
  draft 1: noise normalized without signal coupling -> absurd values (1e-40 T/sqrtHz)
  draft 2: ad-hoc Gaussian bandpass x quadratic DC-zero -> WRONG by orders of
           magnitude vs exact CPMG coupling (caught by audit: exact Hahn echo
           coupling is LINEAR in f*T at low frequency, not quadratic)
  draft 3 (this file): exact piecewise coupling integrals for pulsed sequences.

Exact physics:
  For a sinusoidal field B(t) = B0 sin(w t + alpha) and pi-pulses at times
  t_k, the accumulated phase amplitude (maximized over alpha) is
      phi_max = gamma * B0 * |sum_j (-1)^j (exp(i w t_{j+1}) - exp(i w t_j))| / w
  with sign flips at each pulse. The normalized coupling C = phi_max/(gamma B0 T).
  Pulses at t_k = (2k-1) T/(2N), edges include 0 and T.

  Verified against the analytic Hahn-echo closed form:
      C_hahn = |sin^2(pi f T / 2) / (pi f T / 2)|   (~ pi f T/2 linear at low f)

Sensitivity model (order-of-magnitude, honestly labeled):
  eta = projection_phase_noise / (2 pi gamma T dephasing C) * sqrt(T)
  Absolute values are model-dependent; the PROTOCOL COMPARISON and the
  frequency dependence are the robust outputs.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).parent / "dd_band_result.json"

GAMMA_HZ_PER_T = 28.024e9
T2_STAR_S = 5e-6
T2_S = 500e-6


def coupling_ramsey(freq_hz, t):
    """Ramsey free evolution: C = |sinc(f t)|, unity at DC."""
    x = math.pi * freq_hz * t
    if x == 0.0:
        return 1.0
    return abs(math.sin(x) / x)


def coupling_pulsed_exact(freq_hz, t_total, n_pulses):
    """Exact coupling of a pulsed pi-sequence (echo/CPMG/XY-N time structure).

    Piecewise integral of the toggling-frame modulation against a sinusoidal
    field, maximized over the field phase alpha (the modulus of the complex
    sum automatically yields the maximum).
    """
    if freq_hz == 0.0:
        return 0.0  # pulsed sequences refocus static fields exactly
    omega = 2.0 * math.pi * freq_hz
    edges = [0.0] + [(2 * k - 1) * t_total / (2 * n_pulses) for k in range(1, n_pulses + 1)] + [t_total]
    # numerically stable refactorization: exp(iw t2) - exp(iw t1) =
    # exp(iw(t1+t2)/2) * 2i sin(w(t2-t1)/2)  -- no cancellation at small f*T
    zsum = 0j
    for j in range(len(edges) - 1):
        sign = 1.0 if (j % 2 == 0) else -1.0
        t1, t2 = edges[j], edges[j + 1]
        mid = omega * (t1 + t2) / 2.0
        half_width = omega * (t2 - t1) / 2.0
        zsum += sign * complex(math.cos(mid), math.sin(mid)) * 2j * math.sin(half_width)
    return abs(zsum) / (omega * t_total)


def sensitivity(freq_hz, t, coherence, coupling):
    c = max(coupling, 1e-15)
    dephasing = math.exp(-t / coherence)
    phase_slope = 2.0 * math.pi * GAMMA_HZ_PER_T * t * dephasing * c
    projection_phase_noise = 1e-2  # rad, ensemble-NV order of magnitude per shot
    return projection_phase_noise / phase_slope * math.sqrt(t)


# ---- verification of the exact integrator against the Hahn closed form ----
def hahn_closed_form(freq_hz, t):
    u = math.pi * freq_hz * t / 2.0
    if u == 0.0:
        return 0.0
    return abs(math.sin(u) ** 2 / u)

verification = {}
for f in [1e-2, 1.0, 100.0]:
    verification[f"hahn_f{f}hz"] = {
        "exact_integrator": coupling_pulsed_exact(f, T2_S, 1),
        "closed_form": hahn_closed_form(f, T2_S),
    }
hahn_check_passed = all(
    abs(v["exact_integrator"] - v["closed_form"]) / max(v["closed_form"], 1e-30) < 1e-9
    for v in verification.values()
)

probe_freqs = {
    "storage_daily_2.3e-5Hz": 2.3e-5,
    "ripple_1e-2Hz": 1e-2,
    "transient_1Hz": 1.0,
    "khz_band_1kHz": 1000.0,
}

rows = {}
for label, f in probe_freqs.items():
    rows[label] = {
        "ramsey_dc_t4us": sensitivity(f, T2_STAR_S * 0.8, T2_STAR_S, coupling_ramsey(f, T2_STAR_S * 0.8)),
        "echo_n1_T500us": sensitivity(f, T2_S, T2_S, coupling_pulsed_exact(f, T2_S, 1)),
        "cpmg8_T2ms": sensitivity(f, 2e-3, T2_S * 2.8, coupling_pulsed_exact(f, 2e-3, 8)),
    }

output = {
    "verification_exact_vs_closed_form": verification,
    "verification_passed": hahn_check_passed,
    "probe_frequencies": rows,
    "interpretation": {
        "physics": "exact pulsed coupling vanishes LINEARLY as f->0 for echo/CPMG (Hahn: pi f T/2), so DC/slow signals are refocused away by design; Ramsey keeps unity coupling at DC. At pipeline frequencies (mHz-Hz) pulsed sequences are worse by many orders of magnitude.",
        "design_verdict": "dynamical decoupling REFUTED for the pipeline monitoring spectrum with exact mathematics; correct quantum modality is DC continuous magnetometry (OPM-style or CW-NV), matching the infrastructure literature.",
    },
}
OUT.write_text(json.dumps(output, indent=2))
print(json.dumps({"verification_passed": hahn_check_passed, "rows": rows}, indent=2))
sys.exit(0 if hahn_check_passed else 1)
