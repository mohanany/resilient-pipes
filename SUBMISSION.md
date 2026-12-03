# Resilient Pipes in Hydrogen Service: An Evidence-Gated Assessment of Where Quantum Technology Actually Helps

**qBraid 2026 Quantum Applications Hackathon — GTI Challenge: Developing More Resilient Pipes**

## Executive summary

We asked a question most quantum-application projects skip: *does the quantum
candidate actually change an engineering decision?* Before building anything, we
inverted the engineering models and propagated each candidate quantum improvement
through the full chain to the operator's decision variables — allowable hydrogen
blend, reassessment interval, remaining life. Three quantum candidates were
evaluated with one consistent measure:

1. **Quantum computing for hydrogen-materials chemistry — REFUTED, twice, with
   evidence.** Neither the passivation kinetics uncertainty nor the trap binding
   energy uncertainty flips any pipeline integrity decision at service conditions.
2. **Quantum magnetic sensing for chronic damage — CONDITIONALLY SUPPORTED in a
   narrow, physically-defined niche.** Passive continuous monitoring of damage
   evolution at critical locations, where classical sensors fail for physical
   (not technological) reasons.
3. **Quantum optical sensing for acute leaks — OPEN, structurally promising.**
   Raman detection of H2 is photon-starved — the best structural match for
   quantum noise reduction — but the advantage is modest and environment-dependent.

Our deliverable is the map, the validated engineering chain that any quantum
claim must connect to, real quantum artifacts for the surviving path, and — as
far as we can determine — the first documented application of decision-relevance
inversion to quantum technology assessment for infrastructure.

---

## 1. The problem and why it is hard

Hydrogen service degrades steel pipelines through hydrogen-assisted fatigue crack
growth and interacts with the existing corrosion threat. The consequences are
quantified in official sources:

- Hydrogen accelerates fatigue crack growth by an order of magnitude or more
  compared to air (ASME CC2938 design curves; Sandia FCGR data).
- Kiefner/PHMSA Task 4 (USDOT contract 693JK32310011POTA): hydrogen service
  compresses remaining life and directly affects integrity-management
  reinspection intervals — flaws benign in natural gas service become
  life-limiting in hydrogen service.
- PHMSA incident data (exposure-normalized by us, mileage validated within 0.5%
  of the published national table): corrosion incident rates on transmission
  pipelines run 0.03-0.10 per 1000 mile-years even before hydrogen service begins.

The integrity decisions that matter to an operator: allowable blend fraction,
reassessment interval, remediation timing, operating pressure. Every quantum
claim in this domain must terminate in one of those decisions or it is noise.

## 2. The method: decision-relevance gating

For each candidate quantum contribution, two gates, evaluated before investment:

**Gate A — decision relevance.** Invert the engineering model across the
uncertainty band of the target quantity: does the achievable accuracy of the
quantum method change any decision at real service conditions? If the decision
is invariant across the entire uncertainty band, no accuracy improvement matters —
regardless of how impressive the quantum method is.

**Gate B — classical competition.** Compare against the best available classical
method at the same task, not the worst. If experiment or classical computation
already delivers the needed accuracy, the quantum case must be argued in the
regime where the classical method physically cannot operate — or not at all.

## 3. Quantum computing: two independent refutations

### 3.1 Passivation chemistry (fatigue inhibition by oxygen)

The leading mechanistic model (Somerday et al., Acta Materialia 2013) contains a
phenomenological passivation parameter z_pass uncertain by a factor of ~60 —
exactly the kind of molecular-scale uncertainty quantum chemistry is usually
invoked to resolve. We inverted the model: what oxygen concentration is required
to suppress hydrogen-accelerated fatigue, across the z_pass uncertainty band, at
real service frequencies?

| service regime | required O2 at z=6 | required O2 at z=0.1 |
|---|---|---|
| daily storage cycling (2.3e-5 Hz) | 1.6e-4 vppm | 2.7e-6 vppm |
| fastest compressor ripple (1e-2 Hz) | 9.9e-4 vppm | 1.7e-5 vppm |

Both bounds lie orders of magnitude below any plausible oxygen contamination
(0.01-5 vppm): the inhibition verdict is identical across the entire uncertainty
band, in every service regime including compressor-station ripple. The factor-60
molecular uncertainty is invisible to the engineering decision. *Refuted by
Gate A.* The residual low-frequency physics gap is a measurement gap, not a
computation gap (per the NIST-consistent literature).

### 3.2 Trap binding energies for embrittlement assessment

The second candidate: quantum chemistry for hydrogen-trap binding energies E_b
feeding embrittlement toughness (K_IH) and blend-limit decisions. We audited an
existing prototype implementation (DFT method spread on Fe-H bonds of 0.16-0.95
eV — a genuine classical-method failure; working UCCSD-VQE artifacts; DF-QPE
resource estimates at 1e9-1e10 Toffoli scale).

The Oriani-equilibrium chain is sensitive to E_b only inside a narrow occupancy-
transition window (~0.4-0.55 eV at 298 K). Literature TDS measurements on actual
pipeline steels show the embrittlement-relevant reversible traps (grain boundaries,
dislocations) bind at 0.09-0.35 eV — below the window — and embrittlement
susceptibility correlates with reversible-trap ratios (kinetics of mobile hydrogen
supply), not equilibrium deep-trap occupancy. The sensitivity the chain displays
is an artifact of placing the nominal value inside the window. Meanwhile TDS
experiments on actual X52/X65 pipe — including weld subzones — are routine
published practice: for existing assets, experiment already wins. *Refuted by
Gate A and Gate B independently.* A quantum-computing niche survives in new-alloy
design, outside the integrity-management scope of this challenge.

(The computational machinery remains valid as a capability demonstration and is
archived in inventory/ — it is honest evidence of what the methods can do, applied
to a problem where they cannot matter.)

## 4. Quantum sensing: what survives

### 4.1 The physics-defined niche (magnetic branch)

Hydrogen service compresses damage timescales (Kiefner/PHMSA, official). Integrity
therefore depends on tracking damage evolution continuously — yet the endorsed
current practice (pressure-cycle counting + fatigue models, per ENTSOG/GIE)
tracks the loading, not the damage. Direct continuous sensing exists for metal
loss (UT arrays, 0.025 mm trending accuracy) but not for the passive,
low-frequency (mHz-Hz), stress-linked magnetic signatures of crack/corrosion
evolution — where induction coils physically lose sensitivity (output scales as
dΦ/dt) and quantum magnetometers (OPM, NV) remain sensitive. Confirmed by the
2026 review in Measurement: OPMs strongest exactly in this regime; repeatability
under field variability is the governing constraint.

Gate evaluation honestly reported:
- G1 measurement chain: in the passive SMFL regime (signals of uT-nT class,
  literature-anchored at ~25 uT maximum surface variation, doi 10.3233/JAE-180031)
  the classical MMM floor of 0.5 uT is already exceeded at ~5-10 mm standoff —
  coating or insulation alone places the sensor in the quantum-only regime.
  An earlier draft mixed active-MFL magnitudes into this table; caught in audit
  and corrected (the correction strengthens the niche).
- G2 engineering value: PASSED — the conversion chain to decisions is validated
  end-to-end (Section 5).
- G3 classical race: NARROW — classical MFL with lift-off compensation achieves
  2-3% depth error in laboratory active inspection; permanent UT arrays trend at
  0.025 mm. The quantum case is NOT a general replacement; it is coverage where
  passive continuous measurement is physically impossible classically.
- G4 cost: OPEN — quantum hardware cost data not established.

### 4.2 The quantum artifact: Ramsey-protocol simulation

The measurement primitive was simulated at qubit level on the local qiskit
simulator: Ramsey π/2–evolution–π/2 with exact NV gyromagnetic physics
(28.024 GHz/T). Fringe physics verified (cosine fringe with revival). Idealized
single-center floor 164 pT/√Hz at 4 μs evolution — the correct order connecting
to the pT-fT/√Hz ensemble literature. This is a protocol-level demonstration,
honestly labeled: it establishes the measurement physics, not field hardware.

Protocol-selection analysis executed with exact analytical filter functions
(`dd_band_design.py`, integrator verified against the Hahn-echo closed form to
1e-9): pulsed sequences (echo/CPMG/XY-style) refocus DC and slowly-varying
fields BY DESIGN — their coupling vanishes linearly as frequency approaches
zero — while pipeline monitoring signals live at mHz-Hz, three to six orders
below the kHz bands where pulsed sequences operate. Ramsey free evolution
keeps unity coupling at DC. Conclusion, convergent with the literature
(Rev. Mod. Phys. 92, 015004): dynamical decoupling is the wrong tool for this
spectrum; the correct quantum modality is continuous DC magnetometry
(OPM-style or CW-NV) — exactly what the infrastructure literature deploys.

### 4.3 Optical branch: reconnaissance verdict

Squeezed-comb IR spectroscopy — the flagship quantum-enhanced gas sensing
technique — is physically blind to hydrogen (homonuclear, no dipole-allowed IR
transitions). The hydrogen-visible optical channel is Raman scattering, which is
photon-starved — structurally the best-matched quantum-optics use case in the
pipeline domain. Demonstrated quantum advantage in gas spectroscopy is currently
modest (2-3 dB noise reduction, ~2× speedup) and applies only where shot noise,
not background, dominates — i.e., dark enclosed spaces such as compressor
stations and valve pits, not open daylight paths. Verdict OPEN pending
noise-budget analysis; documented as reconnaissance, not claimed as a result.

## 5. The validated engineering chain

Every load-bearing number in this work traces to an acceptance test or a
primary-source constant:

| link | evidence |
|---|---|
| HELPR fatigue crack evolution | reproduces the published IPC2024-134173 life prediction at ratio 0.991; measured test life 636 vs predicted 344 cycles confirms the published conservatism claim |
| Modified B31G corrosion burst | reproduces an independent industry worked example at 0.012% deviation; analytic defect-free limit exact |
| PHMSA exposure normalization | computed transmission mileage within 0.2-0.5% of the published national table; corrosion rates 0.033-0.103 per 1000 mile-years (2018-2024) |
| depth-uncertainty sensitivity | ±10% wall sizing tolerance swings fatigue life by factor 1.97 (HELPR chain) and burst margin by ~10% (B31G chain) |
| operator value of precision | sizing improvement ±10%→±2.5% wall extends the reassessment interval by 3.2 years in the reference corrosion scenario |

One refutation inside the chain itself, documented honestly: hydrogen does NOT
amplify the relative value of sizing precision (amplification factor 1.026 ≈ 1) —
depth sensitivity is set by the shared K(a) geometry in both environments. The
hydrogen-specific argument is timescale compression (Kiefner), not sensitivity
amplification.

## 6. Negative evidence map — the credibility asset

1. Quantum computing for passivation: refuted (Section 3.1).
2. Quantum computing for trap energies in integrity assessment: refuted (3.2).
3. Hydrogen amplifies sizing value: refuted, factor 1.026 (Section 5).
4. Naive point-dipole magnetic forward model: refuted (nonphysical near field),
   replaced with anchored falloff model.
5. Ramsey slope-at-zero analysis error: caught and corrected to quadrature
   operation — documented in the artifact itself.
6. Squeezed-comb IR for hydrogen: physically blind — the trap that
   marketing-driven projects fall into; documented so others avoid it.
7. Dynamical decoupling for pipeline-spectrum sensing: refuted with exact
   filter mathematics — pulsed sequences refocus the very DC/slow fields that
   carry the damage information.
8. Ad-hoc Gaussian filter approximation in the first DD draft: wrong by orders
   of magnitude vs exact coupling (Hahn echo couples LINEARLY in f·T at low
   frequency, not quadratically); caught in audit, replaced by exact piecewise
   integrals verified against the closed form.
9. Active-MFL magnitudes used in the passive-monitoring gate table: regime
   mixup caught in audit; corrected table places the quantum-only passive
   regime at ~5-10 mm standoff rather than ~20 mm.

## 7. Honest limitations

- The magnetic forward model is parametric (anchored bands), not finite-element.
- The Ramsey simulation is idealized (perfect readout); real optical contrast and
  collection efficiency degrade single-center sensitivity to the nT/√Hz class.
- Sizing tolerances are industry-typical assumptions pending API 1163 verification.
- The passive SMFL forward table is order-of-magnitude (anchored surface
  magnitude + parametric cubic falloff), not finite-element; field magnitudes
  in soil-covered, coated geometries need measurement anchoring.
- The integration demo (simulated damage -> noisy sensor -> decision chain)
  is specified but not executed before the submission deadline — stated
  plainly, not implied as done.
- The optical branch is reconnaissance-level.

## 8. What we claim, precisely

For hydrogen-service pipelines, quantum technology contributes where the physics
leaves no classical alternative: continuous passive monitoring of damage evolution
at critical locations, in the low-frequency regime where induction-based sensing
vanishes. Quantum computing contributes nothing to the integrity decisions of
existing pipelines — and we can show it, twice, with numbers. The framework that
produced these verdicts is reusable for any quantum-application assessment:
invert the decision before building the device.

## Artifact index

- `src/material_state/` — corrosion.py (validated B31G), passivation.py
- `artifacts/analysis/acceptance/` — HELPR + B31G acceptance tests, all passing
- `artifacts/stageE/` — z_pass inversion, depth sensitivity, refutation test
- `artifacts/stageG/` — Ramsey simulation + result, sensing gates
- `artifacts/stageH/` — operator value integration
- `artifacts/analysis/` — PHMSA mileage validation + corrosion rates
- `unified/` — FOUNDATION, APPROACH, verdicts, optical landscape
- `negative-results.md` — the complete negative evidence record
