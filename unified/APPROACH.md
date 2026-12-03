# THE APPROACH — final architecture, rebuilt on verified ground

Date: 2026-12-02. Written after: (1) refuting quantum computing twice with evidence,
(2) refuting the sizing-amplification framing, (3) searching the literature for each
component before building it. Nothing in this document is built on sand.

Status note added 2026-12-03: this file is preserved as the plan written before the
final Stage G evidence was complete. Two forward-looking statements are now superseded:
the dynamical-decoupling sensor-design branch was refuted for the mHz-Hz pipeline
spectrum (`artifacts/stageG/dd_band_result.json` and `negative-results.md`), and the
integrated decision demo has now been executed (`artifacts/integration/integration_demo_result.json`).
The correct sensing modality identified by the evidence is continuous DC magnetometry,
not pulsed dynamical decoupling.

## Design rule applied throughout

Every component was checked against prior art before inclusion. Components already
existing in the literature are CITED, not rebuilt. Only the pieces not found in any
search are built as new.

## What already exists — we cite, we do not rebuild

| component | existing solution | our use |
|---|---|---|
| hydrogen compresses remaining life, affects reinspection intervals | Kiefner/PHMSA Task 4 report (AFGROW + Sandia FCGR data) | cited as the official validation of the need — foundation, not novelty |
| continuous crack-growth monitoring necessary | ENTSOG/GIE European position: monitor using operational pressure data | cited — and note: their solution is cycle-counting + modeling, NOT direct damage sensing |
| quantum sensing for pipelines | Sci. Reports 2026 NV tomography, PipeChina 2026, Fraunhofer | cited as competition; all are INSPECTION-oriented, active or episodic |
| value-of-inspection-precision | IPC2018/IPC2016 probabilistic VoI literature | cited; we do not rebuild |
| validated engineering chains | our own HELPR (0.991) + B31G (0.012%) | the verified conversion machinery |

## The gap that survives all searches — the real problem statement

Hydrogen service compresses damage timescales (Kiefner, official). Therefore
integrity depends on TRACKING damage evolution, not episodic snapshots. But:

- The ENTSOG-endorsed current approach (pressure-cycle counting + fatigue models)
  tracks the LOADING, not the DAMAGE. It cannot localize which of thousands of
  girth welds is actually cracking, and it inherits all model uncertainty.
- Direct continuous damage sensing exists classically (UT arrays, gPIMS) but only
  for metal LOSS at the sensor point — not for stress/fatigue-crack evolution,
  not passive, not through thick coating, and not at the low frequencies (mHz-Hz)
  of real pressure-cycle accumulation.
- Quantum magnetometry reviews confirm: passive stress-linked fields at these
  frequencies are exactly where coils physically fail and OPMs/NV remain sensitive.

THE PROBLEM: passive, continuous, quantitative sensing of damage evolution at
known critical locations in hydrogen-service pipelines, where the signal class
(weak, low-frequency, stress-linked) is physically inaccessible to classical receivers.

## The five pieces we build — none found in prior art searches

1. DECISION-RELEVANCE FRAMEWORK (methodology, novel per our searches):
   invert the engineering model across the uncertainty band before investing in
   any quantum method. Demonstrated on three cases with two refutations —
   the reusable artifact is the method itself, documented in unified/.

2. BAND-MATCHED QUANTUM SENSOR DESIGN (real quantum work, replacing the toy):
   the monitoring signal lives in a specific band (mHz-Hz, the pressure-cycle
   spectrum of hydrogen storage). The sensor design problem is real quantum
   metrology: dynamical-decoupling sequence selection (CPMG/XY8) whose filter
   function matches the signal band while rejecting noise, sensitivity vs
   coherence time tradeoffs, quantum Fisher information of the estimation.
   Simulated honestly at the density-matrix/filter-function level — not a
   one-qubit cosine demo. This is the qBraid-relevant computational core.

3. REQUIREMENT DERIVATION (engineering, quantitative):
   from the validated HELPR chain backward: what depth-change resolution at
   what sampling cadence does damage tracking need, to beat the Kiefner-style
   model-only approach in prediction error? The answer becomes the sensor spec.

4. INTEGRATED DECISION DEMO (the operator-visible artifact):
   simulated damage evolution -> sensor model with noise -> inversion ->
   HELPR/B31G validated chain -> reassessment/derating decision, compared
   against the classical alternatives honestly (UT array, cycle counting).

5. NEGATIVE-EVIDENCE MAP (the rigor differentiator):
   every refutation documented with decisive evidence. In a hackathon judged on
   plausibility of quantum advantage, this is the credibility asset no competing
   team will have.

## What this approach does NOT claim

- No quantum computing claim of any kind — refuted twice, documented.
- No general replacement of ILI or existing monitoring — classical wins there, documented.
- No sensitivity numbers beyond literature-anchored floors — the sensor design
  optimizes the PROTOCOL, hardware performance is quoted from published demonstrations.
- No novelty claim for timescale compression itself — Kiefner/PHMSA owns it; we build
  the measurement answer to the need they documented.

## Execution order (next actions)

1. Build piece 3 first (requirement derivation — pure validated-chain computation,
   cheap, and it defines what piece 2 must achieve).
2. Then piece 2 (quantum sensor design simulation — the main quantum artifact).
3. Then piece 4 (integration demo).
4. Pieces 1 and 5 are already substantively built; consolidate into final report.
