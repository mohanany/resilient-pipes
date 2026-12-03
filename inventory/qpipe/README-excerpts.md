# qpipe README excerpts (archived, unaudited)

Source file: `/home/mdeb/Downloads/pipeleakchallenge/qpipe/README.md`.
Copied verbatim on 2026-12-03 for audit context. These excerpts preserve qpipe's
own claims; they are **not** independently validated by this archive. Numeric
values below are inherited qpipe claims, not endorsed constants.

## Results (all reproduced by `scripts/`, numbers from `results/*.json`)

**1. Classical methods disagree on one Fe–H bond** (`figures/fig1_method_spread.png`).
H bridging two Fe atoms at the bcc nearest-neighbour distance (2.48 Å), def2-SVP, high-spin
ground states (2S = 7 for Fe₂H, 6 for Fe₂), all SCF solutions stability-followed:

| Method | PBE | BLYP | TPSS | r²SCAN | B3LYP | PBE0 | ROHF | UCCSD(T) |
|---|---|---|---|---|---|---|---|---|
| E_bind (eV) | 0.75 | 0.50 | 0.80 | 0.71 | 0.16 | 0.32 | 0.95 | 0.13 |

The DFT values span 0.65 eV (σ = 0.26 eV). The "gold standard" UCCSD(T) is not a reliable reference
here: its UHF reference is spin-contaminated (⟨S²⟩ = 15.9 vs 15.75 for Fe₂H, 13.8 vs 12.0 for Fe₂),
Fe₂H's UHF has residual instabilities, and different UHF solutions shifted its binding energy by
about 0.1 eV during development. This is the multireference regime where quantum algorithms are
expected to matter.

**2. Exact classical treatment hits a wall** (`fig4_scaling.png`, left). CASCI correlation energy
is not converged with active-space size: −8.7, −12.8, −29.3 mHa at 10, 12, 14 orbitals. Determinants
go 450 → 1.5×10⁴ → 3.6×10⁵. A realistic trap (a few-atom Fe cluster with 3d shells, plus the H and its
neighbours) needs 40–100+ active orbitals, which is beyond exact diagonalisation.

**3. Quantum solver in the loop** (`fig5_vqe.png`). Frozen-SOMO active space (4 orbitals,
8 qubits, 361 Pauli terms). UCCSD-VQE with 26 parameters reaches **0.016 mHa** from exact
diagonalisation (99.7% of active-space correlation). The identical state is exported as a gate
circuit (281 CX, depth 640) and measured in 73 qubit-wise commuting groups.
`scripts/qbraid_run.py --local` reproduces the energy from samples (−0.9 mHa shot error at
20k shots per group). The `--device` path targets qBraid devices.

## Honest limits (and what replaces each)

- **The Fe₂H cluster is a proxy.** It measures method disagreement on a real Fe–H bond, not a
  trap energy. Next step: embed the trap (vacancy, grain boundary, carbide interface) in a periodic
  DFT host (DMET or projection embedding) and solve the active region with the quantum solver.
- **The nominal E_b = 0.47 eV is an assumption** chosen to sit in the transition region. `--eb`
  changes it.
- **The cluster DFT spread (0.26 eV) overstates** the error on *differences* of energies (trap vs
  lattice site), which partly cancels. We therefore also show 0.10 eV (assumed typical).
- **The toughness surrogate** `K_IH = K_air·(φ(θ)/φ(0))^m` with m = 0.5, K_air = 150 MPa√m is
  uncalibrated. It must be fitted to measured K_IH in gaseous H₂ (GTI / Sandia datasets) before
  engineering use. Sieverts constants follow ~27 kJ/mol solution enthalpy and α-Fe
  room-temperature solubility. All parameters are in `SteelParams`.
- **No live QPU run yet.** The qBraid path is written but has only run against the local sampler.
- **Data loaders not run against live data here.** The workspace could not reach
  materialsproject.org or phmsa.dot.gov. Run `data_mp.py` with `MP_API_KEY`, and `data_phmsa.py` on the
  downloaded ZIP. The PHMSA script prints the columns it matched; check them.

## Run it

```bash
pip install -r requirements.txt
python scripts/run_chemistry.py          # ~25 min on 2 cores (cached after the first run)
python scripts/run_integrity.py          # seconds; figures/ + results/integrity.json
python scripts/qbraid_run.py --local     # sampled-energy check of the VQE circuit
python -m pytest -q tests                # consistency tests (~10 s)
# optional data
MP_API_KEY=... python -m qpipe.data_mp
python -m qpipe.data_phmsa data/<flagged_files>.zip
```
