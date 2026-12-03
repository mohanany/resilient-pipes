"""Generate all presentation charts — dark engineering identity, real project data only."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).parent
STEEL, PANEL = "white", "white"
INK, DIM, FAINT = "#1A2733", "#5A6B7A", "#8B99A6"
CYAN, RED, GREEN, AMBER = "#0F8B8D", "#C0392B", "#1E8449", "#B9770E"

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.edgecolor": "#9AA5B1", "axes.labelcolor": "#42525F", "text.color": "#1A2733",
    "xtick.color": "#42525F", "ytick.color": "#42525F", "grid.color": "#DCE3E9",
    "grid.linewidth": 0.7, "font.size": 13, "axes.titlesize": 16,
    "axes.titleweight": "bold", "figure.dpi": 200, "axes.axisbelow": True,
})

SOURCES = {
    "chart1_o2_refutation.png": "computed: artifacts/stageE sensitivity chain (validated passivation model, Somerday Table A1)",
    "chart2_timescale_compression.png": "computed: HELPR crack-evolution engine, executed locally (H2 chain vs air Paris law)",
    "chart3_dd_verdict.png": "exact coupling integrals verified vs Hahn closed form (1e-9); absolute scale order-of-magnitude",
    "chart4_passive_niche.png": "parametric model: surface anchor <=25 uT measured (doi 10.3233/JAE-180031), cubic falloff assumed",
    "chart5_trap_window.png": "schematic: TDS band measured literature, window from chain analysis, DFT spread computed",
    "chart6_helpr_validation.png": "344 computed locally; 347 published IPC2024-134173; 636 measured test I1",
    "chart7_b31g_validated.png": "computed live from src/material_state/corrosion.py (acceptance-tested implementation)",
}

def savefig(fig, name):
    fig.text(0.005, -0.045, "source: " + SOURCES.get(name, ""), fontsize=9, color="#8B99A6")
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.35)
    plt.close(fig)
    print("written:", name)

# ── 1. O2 critical concentrations — the first refutation
fig, ax = plt.subplots(figsize=(10.5, 5.2))
regimes = ["daily storage\n2.3e-5 Hz", "slow transmission R=0.5\n1e-5 Hz",
           "fast storage\n2.8e-4 Hz", "compressor ripple R=0.9\n1e-2 Hz"]
lo = np.array([2.7e-6, 3.7e-7, 3.3e-5, 3.7e-7])   # z_pass=0.1 end; ripple uses the conservative extreme as floor
hi = np.array([1.6e-4, 2.2e-5, 2.0e-3, 1e-3])     # z_pass=6 end; ripple is a ceiling statement (<=1e-3 both extremes)
mid = np.sqrt(lo * hi)
ypos = np.arange(len(regimes))
ax.barh(ypos, hi - lo, left=lo, height=0.52, color=RED, alpha=0.85, zorder=3)
for i, (a, b) in enumerate(zip(lo, hi)):
    ax.text(b * 1.6, i, f"{a:.0e} – {b:.0e} vppm", va="center", color=INK, fontsize=12)
ax.set_yticks(ypos); ax.set_yticklabels(regimes, fontsize=12)
ax.set_xscale("log"); ax.set_xlim(1e-8, 1e-1)
ax.set_xlabel("critical O2 concentration required to flip the decision (vppm, log scale)")
ax.set_title("Even perfect quantum chemistry changes nothing — required O2 sits orders below reality")
ax.grid(axis="x", zorder=0)
savefig(fig, "chart1_o2_refutation.png")

# ── 2. Timescale compression H2 vs air
fig, ax = plt.subplots(figsize=(10.5, 5.2))
labels = ["shallow flaw", "nominal flaw", "deep flaw"]
h2 = [456, 344, 232]; air = [15524, 11941, 8107]
x = np.arange(3); w = 0.36
ax.bar(x - w/2, air, w, color=CYAN, label="air (Paris law)", zorder=3)
ax.bar(x + w/2, h2, w, color=RED, label="hydrogen (FCG9 chain)", zorder=3)
for xi, v in zip(x - w/2, air): ax.text(xi, v * 1.15, f"{v:,}", ha="center", color=CYAN, fontsize=11)
for xi, v in zip(x + w/2, h2): ax.text(xi, v * 1.15, str(v), ha="center", color=RED, fontsize=11)
ax.set_yscale("log"); ax.set_ylim(100, 60000)
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=12)
ax.set_ylabel("cycles to a/t = 0.8 (log scale)")
ax.set_title("Hydrogen compresses damage timescales ~35× — the case for continuous monitoring")
ax.legend(frameon=False, fontsize=12)
ax.grid(axis="y", zorder=0)
savefig(fig, "chart2_timescale_compression.png")

# ── 3. DD verdict — exact coupling sensitivity curves
GAMMA = 28.024e9
def coupling_echo(freq, t_total):
    omega = 2 * math.pi * freq
    edges = [0.0, t_total / 2, t_total]
    zsum = 0j
    for j in range(2):
        sign = 1.0 if j % 2 == 0 else -1.0
        t1, t2 = edges[j], edges[j + 1]
        mid = omega * (t1 + t2) / 2
        hw = omega * (t2 - t1) / 2
        zsum += sign * complex(math.cos(mid), math.sin(mid)) * 2j * math.sin(hw)
    return abs(zsum) / (omega * t_total) if freq > 0 else 0.0
def coupling_ramsey(freq, t):
    xx = math.pi * freq * t
    return 1.0 if xx == 0 else abs(math.sin(xx) / xx)
def sens(freq, t, coh, coupling):
    cc = max(coupling, 1e-15)
    slope = 2 * math.pi * GAMMA * t * math.exp(-t / coh) * cc
    return 1e-2 / slope * math.sqrt(t)

freqs = np.logspace(-6, 4, 500)
T_R, T_E = 4e-6, 500e-6
ramsey = [sens(f, T_R, 5e-6, coupling_ramsey(f, T_R)) for f in freqs]
echo = [sens(f, T_E, 500e-6, coupling_echo(f, T_E)) for f in freqs]
fig, ax = plt.subplots(figsize=(11, 5.6))
ax.axvspan(1e-5, 2, color=AMBER, alpha=0.15, zorder=0)
ax.text(3e-5, 2e-5, "pipeline monitoring\nspectrum (mHz–Hz)", color=AMBER, fontsize=12)
ax.loglog(freqs, ramsey, color=GREEN, lw=2.6, label="Ramsey / DC continuous mode", zorder=3)
ax.loglog(freqs, echo, color=RED, lw=2.6, label="spin echo / pulsed DD", zorder=3)
ax.set_xlabel("signal frequency (Hz)"); ax.set_ylabel("sensitivity (T/√Hz) — lower is better")
ax.set_title("Exact filter mathematics: pulsed sequences refocus the very signals we need")
ax.legend(frameon=False, fontsize=12)
ax.grid(True, which="both", zorder=0)
savefig(fig, "chart3_dd_verdict.png")

# ── 4. Passive niche — signal vs standoff
fig, ax = plt.subplots(figsize=(11, 5.6))
standoff = np.logspace(0, 2.1, 300)  # mm
upper = 25.0 * (2.0 / standoff) ** 3   # uT, anchored at 25 uT max at 2 mm
lower = 1.0 * (2.0 / standoff) ** 3
ax.fill_between(standoff, lower, upper, color=CYAN, alpha=0.30, zorder=2, label="passive SMFL signal band (cubic falloff)")
ax.axhline(0.5, color=RED, ls="--", lw=2, zorder=3)
ax.text(1.15, 0.62, "classical MMM floor 0.5 µT", color=RED, fontsize=12)
ax.axhline(1e-6, color=GREEN, ls="--", lw=2, zorder=3)
ax.text(18, 2.2e-6, "ensemble NV / OPM floor ~1 pT", color=GREEN, fontsize=12)
ax.axvspan(5, 130, color=GREEN, alpha=0.10, zorder=0)
ax.text(11, 40, "quantum-only regime:\nclassical fails, quantum survives", color=GREEN, fontsize=13, fontweight="bold")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("standoff distance (mm)"); ax.set_ylabel("magnetic signal (µT, log scale)")
ax.set_title("The passive niche: coating thickness alone exceeds the classical floor")
ax.legend(frameon=False, loc="lower left", fontsize=11)
ax.grid(True, which="both", zorder=0)
savefig(fig, "chart4_passive_niche.png")

# ── 5. Trap window circularity
fig, ax = plt.subplots(figsize=(11, 4.6))
ax.axvspan(0.09, 0.35, color=CYAN, alpha=0.25)
ax.text(0.15, 0.62, "measured TDS on real X52/X65\n0.09–0.35 eV", color=CYAN, fontsize=12, ha="center")
ax.axvspan(0.4, 0.55, color=AMBER, alpha=0.25)
ax.text(0.475, 0.2, "decision-sensitive window\n0.4–0.55 eV", color=AMBER, fontsize=12, ha="center")
ax.axvline(0.47, color=RED, lw=2.5, ls="--")
ax.text(0.478, 0.85, "nominal E_b = 0.47 eV placed inside the window", color=RED, fontsize=11.5)
ax.annotate("", xy=(0.16, -0.18), xytext=(0.95, -0.18), arrowprops=dict(arrowstyle="<->", color=DIM))
ax.text(0.55, -0.3, "DFT method spread on Fe–H: 0.16–0.95 eV — real classical disagreement, in a place where it cannot matter",
        color=DIM, fontsize=11, ha="center")
ax.set_xlim(0, 1.0); ax.set_ylim(-0.42, 1.0)
ax.set_yticks([]); ax.set_xlabel("hydrogen trap binding energy (eV)")
ax.set_title("Candidate 2: the sensitivity was engineered into the model, not found in the steel")
savefig(fig, "chart5_trap_window.png")

# ── 6. HELPR validation bars
fig, ax = plt.subplots(figsize=(9.5, 5.0))
names = ["our HELPR\nreproduction", "published IPC2024\nprediction", "measured test\nlife (I1)"]
vals = [344, 347, 636]
cols = [CYAN, DIM, GREEN]
bars = ax.bar(names, vals, color=cols, width=0.55, zorder=3)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + 14, str(v), ha="center", color=INK, fontsize=14, fontweight="bold")
ax.set_ylabel("cycles to a/t = 0.8")
ax.set_title("Validated engine: reproduction ratio 0.991 — and conservative vs measurement")
ax.set_ylim(0, 760)
ax.grid(axis="y", zorder=0)
savefig(fig, "chart6_helpr_validation.png")

# ── 7. B31G burst pressure curves — real model output
from material_state.corrosion import CorrodedPipeAssessment
pipe = CorrodedPipeAssessment(outer_diameter_m=0.508, wall_thickness_m=0.0074, smys_mpa=359.0)
depths_mm = np.linspace(0.2, 5.0, 60)
mod = [pipe.burst_pressure_modified_b31g_mpa(d * 1e-3, 0.140) for d in depths_mm]
orig = [pipe.burst_pressure_original_b31g_mpa(d * 1e-3, 0.140) for d in depths_mm]
fig, ax = plt.subplots(figsize=(10.5, 5.2))
ax.plot(depths_mm, mod, color=CYAN, lw=2.6, label="Modified B31G (ours, acceptance-tested 0.012%)", zorder=3)
ax.plot(depths_mm, orig, color=DIM, lw=2.2, ls="--", label="original B31G", zorder=3)
ax.scatter([1.97], [pipe.burst_pressure_modified_b31g_mpa(0.00197, 0.140)], color=AMBER, s=90, zorder=4)
ax.annotate("published worked example\nreproduced at 0.012% deviation",
            xy=(1.97, pipe.burst_pressure_modified_b31g_mpa(0.00197, 0.140)),
            xytext=(3.1, 10.6), color=AMBER, fontsize=11,
            arrowprops=dict(arrowstyle="->", color=AMBER))
ax.set_xlabel("defect depth (mm) — X52, 508 mm OD, 7.4 mm wall, L=140 mm")
ax.set_ylabel("failure pressure (MPa)")
ax.set_title("The corrosion chain: validated model behavior, correct ordering, exact limits")
ax.legend(frameon=False, fontsize=11.5)
ax.grid(True, zorder=0)
savefig(fig, "chart7_b31g_validated.png")

print("ALL CHARTS DONE")
