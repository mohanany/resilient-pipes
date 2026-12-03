"""Generate PRESENTATION.pptx — 8 slides, dark engineering-certificate identity."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

STEEL, PANEL = RGBColor(0x0B, 0x11, 0x19), RGBColor(0x14, 0x1F, 0x2E)
INK, DIM = RGBColor(0xE8, 0xEE, 0xF4), RGBColor(0x8F, 0xA1, 0xB3)
CYAN, RED, GREEN, AMBER = RGBColor(0x3E, 0xD6, 0xC3), RGBColor(0xE0, 0x5B, 0x4B), RGBColor(0x43, 0xC6, 0x7A), RGBColor(0xE8, 0xA3, 0x3D)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
blank = prs.slide_layouts[6]

def slide():
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = STEEL
    return s

def box(s, l, t, w, h):
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tb.text_frame.word_wrap = True
    return tb.text_frame

def para(tf, text, size, color=INK, bold=False, first=False, space_after=6, mono=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_after = Pt(space_after)
    r = p.add_run(); r.text = text
    f = r.font; f.size = Pt(size); f.color.rgb = color; f.bold = bold
    f.name = "Consolas" if mono else "Calibri"
    return p

def stamp(s, text, color, l=0.55, t=6.7):
    tf = box(s, l, t, 12, 0.4)
    para(tf, "[ " + text + " ]", 13, color, bold=True, first=True, mono=True)

def header(s, eyebrow, title, num):
    tf = box(s, 0.55, 0.4, 12.2, 1.9)
    para(tf, eyebrow.upper(), 12, CYAN, bold=True, first=True, mono=True)
    para(tf, title, 30, INK, bold=True)
    tf2 = box(s, 12.35, 7.0, 0.9, 0.4)
    para(tf2, f"{num} / 08", 10, DIM, first=True, mono=True)

# ── 1 TITLE
s = slide()
tf = box(s, 0.7, 1.1, 12, 4.6)
para(tf, "QBRAID × GTI — RESILIENT PIPES HACKATHON", 13, CYAN, bold=True, first=True, mono=True, space_after=18)
para(tf, "Where quantum matters in hydrogen pipeline integrity —", 36, INK, bold=True, space_after=2)
para(tf, "and where it doesn’t.", 36, CYAN, bold=True, space_after=20)
para(tf, "We inverted the question everyone else asks. Not “what can quantum computing do for pipelines?” but “which engineering decision would a quantum device actually change?” Then we tested every candidate against the decision — and published the refutations alongside the survivor.", 16, DIM, space_after=24)
para(tf, "[ 2× REFUTED — quantum computing ]   [ 1× CONDITIONAL SURVIVOR — sensing ]   [ 9× documented negative results ]", 13, AMBER, bold=True, mono=True)

# ── 2 METHOD
s = slide(); header(s, "The method — the contribution itself", "Invert the decision before building the device.", 2)
tf = box(s, 0.7, 2.3, 6.4, 4.6)
for line in [
    ("Gate A — decision inversion.", " Sweep the uncertain input across its full literature band. If no value flips the engineering decision, precision is worthless here."),
    ("Gate B — the classical race.", " Beat the best classical alternative at the same standoff, cost and procedure — not a strawman."),
    ("Result:", " applied to three candidates — two refuted with numbers, one survives conditionally."),
]:
    para(tf, "▸ " + line[0] + line[1], 16, DIM, space_after=14)
tf = box(s, 7.4, 2.2, 5.5, 4.9)
for line, col in [
    ("candidate quantum claim", INK),
    ("  ↓ invert: does input uncertainty flip the decision?", CYAN),
    ("  ├─ no flip across the whole band → REFUTED", RED),
    ("  ↓ yes", CYAN),
    ("  beat the classical incumbent, same geometry?", INK),
    ("  ├─ no → REFUTED, honestly documented", RED),
    ("  └─ yes → conditional case, requirements derived backwards", GREEN),
]:
    para(tf, line, 15, col, mono=True, space_after=12, first=(col is INK and "candidate" in line))

# ── 3 REFUTATION 1
s = slide(); header(s, "Candidate 1 — quantum chemistry for oxygen passivation", "Even a perfect quantum calculation changes nothing.", 3)
tf = box(s, 0.7, 2.4, 6.3, 4.2)
para(tf, "Critical O₂ required for the passivation parameter z_pass to flip a crack-growth decision — every operating regime:", 14, DIM, first=True, space_after=14)
for row in [("daily storage cycling", "2.3e-5 Hz", "1.6e-4 – 2.7e-6 vppm"), ("fast storage", "2.8e-4 Hz", "2.0e-3 – 3.3e-5"), ("slow transmission R=0.5", "1e-5 Hz", "2.2e-5 – 3.7e-7"), ("compressor ripple R=0.9", "1e-2 Hz", "≤ 1e-3 both extremes")]:
    para(tf, f"{row[0]:<28}{row[1]:>12}   {row[2]}", 14, RED, mono=True, space_after=8)
tf = box(s, 7.4, 2.6, 5.4, 4)
para(tf, "Required concentrations sit orders of magnitude below realistic contamination across the entire uncertainty band — no chemistry accuracy, however perfect, reverses the integrity decision.", 16, DIM, first=True)
stamp(s, "REFUTED — Gate A", RED, 7.4, 5.2)

# ── 4 REFUTATION 2
s = slide(); header(s, "Candidate 2 — quantum-computed hydrogen trap energies", "The sensitivity was engineered into the model, not found in the steel.", 4)
tf = box(s, 0.7, 2.5, 7.6, 4.4)
for line in [
    "▸ Decision sensitivity exists only inside a 0.4–0.55 eV window — and the nominal 0.47 eV was placed inside it. Circular by construction.",
    "▸ Measured TDS binding energies on real X52/X65 pipe steels: 0.09–0.35 eV — below the window.",
    "▸ Embrittlement correlates with mobile-hydrogen supply kinetics, not equilibrium deep-trap occupancy — wrong physics for the decision.",
    "▸ TDS on real pipe subzones is routine published practice — experiment already wins for existing assets.",
    "▸ DFT methods genuinely disagree on Fe–H (0.16–0.95 eV spread) — in a place where it cannot matter.",
]:
    para(tf, line, 15, DIM, space_after=13, first=(line.startswith("▸ Decision")))
stamp(s, "REFUTED — Gate A + Gate B independently", RED, 0.7, 6.35)

# ── 5 SURVIVOR
s = slide(); header(s, "The survivor — passive continuous magnetic monitoring", "One regime where classical physics runs out of probe.", 5)
steps = [("Timescale compression", "H2 service shortens damage evolution ~35× (Kiefner/PHMSA)"), ("Tracking > snapshots", "integrity needs continuous damage tracking"), ("The gap", "endorsed practice counts the loading — nobody tracks the damage"), ("The signal", "passive stress fields: µT–nT, mHz–Hz, behind coating"), ("The physics", "induction coils die as dΦ/dt→0 — quantum stays sensitive at DC")]
x = 0.55
for title, body in steps:
    shp = s.shapes.add_shape(1, Inches(x), Inches(2.4), Inches(2.42), Inches(2.0))
    shp.fill.solid(); shp.fill.fore_color.rgb = PANEL; shp.line.color.rgb = RGBColor(0x22, 0x33, 0x49)
    tf = shp.text_frame; tf.word_wrap = True
    para(tf, title, 13, CYAN, bold=True, first=True, space_after=4)
    para(tf, body, 11, DIM, space_after=0)
    x += 2.55
tf = box(s, 0.7, 4.9, 12.2, 1.8)
para(tf, "0.2 mm girth-weld cracks already detected by atomic magnetometers WITHOUT magnetization — PipeChina 2026, independent confirmation of the passive niche.", 15, GREEN, first=True, space_after=10)
para(tf, "Classical MMM floor (0.5 µT) already exceeded at 5–10 mm standoff in the passive regime — coating alone puts you in the quantum-only zone. Signals anchored in literature: max ~25 µT at surface (doi 10.3233/JAE-180031).", 14, DIM)
stamp(s, "PASSED CONDITIONALLY — passive, low-frequency, long-standoff niche only", GREEN, 0.7, 6.7)

# ── 6 QUANTUM ARTIFACT
s = slide(); header(s, "The quantum artifact — executed, not promised", "We ran the qubit physics — and refuted the wrong quantum tool with exact math.", 6)
tf = box(s, 0.7, 2.5, 6.6, 4.2)
for line in [
    "▸ Ramsey protocol simulated on qiskit with exact NV physics (28.024 GHz/T): idealized single-center floor 164 pT/√Hz.",
    "▸ Exact pulsed coupling integrals — verified against the Hahn-echo closed form to 1e-9.",
    "▸ Pulsed sequences (echo/CPMG/XY) refocus DC and slow fields BY DESIGN — coupling vanishes linearly as f→0. Pipeline signals live at mHz–Hz.",
    "▸ Convergent with Rev. Mod. Phys. 92, 015004: the correct quantum modality is continuous DC magnetometry (OPM/CW-NV).",
]:
    para(tf, line, 15, DIM, space_after=13, first=(line.startswith("▸ Ramsey")))
tf = box(s, 7.6, 2.5, 5.2, 4.2)
para(tf, "sensitivity T/√Hz — lower is better", 12, DIM, first=True, mono=True, space_after=10)
for row, col in [("daily storage 2.3e-5 Hz   Ramsey 6.3e-11   echo 3.8e-04", RED), ("ripple 0.01 Hz          Ramsey 6.3e-11   echo 8.8e-07", RED), ("transient 1 Hz          Ramsey 6.3e-11   echo 8.8e-09", RED), ("kHz band 1000 Hz        Ramsey 6.3e-11   echo 1.1e-11 ✓", GREEN)]:
    para(tf, row, 13, col, mono=True, space_after=9)
stamp(s, "DD REFUTED for this spectrum  ·  DC CONTINUOUS MODE CONFIRMED", AMBER, 7.6, 5.9)

# ── 7 VALIDATED CHAIN
s = slide(); header(s, "The validated engineering chain — evidence, not claims", "Every load-bearing number passes a live acceptance test.", 7)
tf = box(s, 0.7, 2.4, 12.2, 3.6)
for row, col in [
    ("fatigue crack evolution (HELPR)      reproduces IPC2024-134173 published life        0.991 ✓", GREEN),
    ("corrosion burst (Modified B31G)      independent industry worked example             0.012% dev ✓", GREEN),
    ("passivation chemistry (Somerday)     physical prefactor re-derived                   0.6% dev ✓", GREEN),
    ("PHMSA exposure normalization         national mileage vs published table             0.2–0.5% ✓", GREEN),
    ("test suite, repo root                pytest, all artifacts collectable               24 passed ✓", GREEN),
    ("operator value of precision          ±10%→±2.5% wall sizing interval extension       +3.2 years", AMBER),
]:
    para(tf, row, 15, col, mono=True, space_after=10, first=(row[0].startswith("fatigue")))
tf = box(s, 0.7, 5.7, 12.2, 1.2)
para(tf, "And our own negative evidence, published not buried: hydrogen amplification factor 1.026 ≈ 1 (refuted by our own test) — naive dipole model produced 38 T (caught, retracted) — 9 documented negative results including two self-audit corrections.", 13, DIM, first=True)

# ── 8 CLAIM
s = slide(); header(s, "What we claim — precisely", "", 8)
tf = box(s, 0.7, 1.6, 12, 4.4)
para(tf, "Quantum computing contributes nothing to the integrity decisions of existing pipelines — and we can show it, twice, with numbers.", 22, RED, bold=True, first=True, space_after=18)
para(tf, "Quantum sensing contributes where physics leaves no classical alternative: continuous passive monitoring of damage evolution, in the low-frequency regime where induction-based sensing vanishes.", 22, CYAN, bold=True, space_after=18)
para(tf, "Honestly bounded: the sensor is a requirements specification derived backwards from decisions, not field hardware; the passive forward model is order-of-magnitude pending anchoring; the optical branch is open reconnaissance. The framework — invert the decision before building the device — is reusable for any quantum-application assessment.", 15, DIM, space_after=16)
para(tf, "evidence: SUBMISSION.md · artifacts/stageE–K · negative-results.md — every number traces to an acceptance test or primary source", 11, DIM, mono=True, space_after=4)
para(tf, "sources: Kiefner/PHMSA · RMP 92, 015004 · Measurement review 2026 · IPC2024-134173 · doi 10.3233/JAE-180031 · PipeChina 2026", 11, DIM, mono=True)

prs.save("/home/mdeb/Downloads/toolbox/quantum-researcher/missions/resilient-pipes-qbraid/PRESENTATION.pptx")
print("PRESENTATION.pptx written,", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
