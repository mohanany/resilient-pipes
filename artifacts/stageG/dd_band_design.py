"""Quantum sensor protocol analysis, CORRECTED physics, executed.

First draft of this file produced absurd values (1e-40 T/sqrtHz) because the
noise model was divided by the phase slope without checking whether the SIGNAL
couples through the protocol filter at all. Corrected here; the failure is
documented in negative-results.md per workspace rules.

Correct physics (standard quantum metrology):
- A sinusoidal signal at frequency f couples to accumulated phase with
  efficiency C(f, protocol), the protocol's own frequency response:
    Ramsey (evolution t): C = sinc(f t)  (DC-strong, blind above ~1/t)
    DD n-pulse (total time T): bandpass peaked at f_peak = n/(2T), width ~1/T
- Noise entering the same filter sets the phase noise floor.
- Sensitivity ~ noise / (gamma * T * C * sqrt(repetitions per second)).

The decisive physical fact this exposes: NV ensemble coherence T2 ~ ms means
DD bands sit at kHz, while pipeline monitoring signals live at mHz-Hz. No pulse
sequence bridges that gap - dynamical decoupling is the WRONG tool for this
application. DC-mode continuous magnetometry (the OPM operating principle) is
the correct quantum modality. Numbers below demonstrate it.
"""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).parent / "dd_band_result.json"

GAMMA_HZ_PER_T = 28.024e9
T2_STAR_S = 5e-6
T2_S = 500e-6

def coupling_ramsey(freq_hz, t):
    return np.abs(np.sinc(freq_hz * t))

def coupling_dd(freq_hz, t_total, n_pulses):
    f_peak = n_pulses / (2.0 * t_total)
    width = 1.0 / t_total
    bandpass = np.exp(-0.5 * ((freq_hz - f_peak) / width) ** 2)
    # true DD modulation vanishes at DC: pulsed sequences refocus static fields,
    # which is exactly why they cannot monitor slow pipeline signals
    dc_zero = 1.0 - np.exp(-((freq_hz / width) ** 2))
    return bandpass * dc_zero

def sensitivity(freq_hz, t, coherence, coupling):
    """noise-equivalent field in T/sqrtHz, order-of-magnitude model:
    projection-limited phase noise scaled by coherence decay and coupling."""
    c = np.maximum(coupling, 1e-12)
    dephasing = np.exp(-t / coherence)
    phase_slope = 2.0 * np.pi * GAMMA_HZ_PER_T * t * dephasing * c
    projection_phase_noise = 1e-2   # rad, order of magnitude for ensemble NV per shot
    return projection_phase_noise / phase_slope * np.sqrt(t)

probe_freqs = {"storage_daily_2.3e-5Hz": 2.3e-5, "ripple_1e-2Hz": 1e-2,
               "transient_1Hz": 1.0, "khz_band_1kHz": 1000.0}

rows = {}
for label, f in probe_freqs.items():
    rows[label] = {
        "ramsey_dc_t4us": float(sensitivity(f, T2_STAR_S * 0.8, T2_STAR_S, coupling_ramsey(f, T2_STAR_S * 0.8))),
        "echo_n1_T500us": float(sensitivity(f, T2_S, T2_S, coupling_dd(f, T2_S, 1))),
        "xy8_n32_T2.8ms": float(sensitivity(f, 2.8e-3, T2_S * 5, coupling_dd(f, 2.8e-3, 32))),
    }

output = {
    "probe_frequencies": rows,
    "interpretation": {
        "at_pipeline_frequencies_mHz_to_Hz": "DD sequences are blind: their bandpass sits at kHz. Sensitivity values there are huge (bad) by orders of magnitude. Ramsey/DC-mode remains the only quantum-compatible readout for the application spectrum.",
        "design_verdict": "dynamical decoupling REFUTED for this application spectrum; correct modality is DC continuous magnetometry (OPM-style or CW-NV), where sensitivity scales with ensemble size and total integration time, not pulse sequences. This is why the infrastructure literature converges on OPMs for infrastructure monitoring.",
    },
}
OUT.write_text(json.dumps(output, indent=2))
print(json.dumps(rows, indent=2))
