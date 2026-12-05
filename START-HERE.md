# START HERE — judge/reviewer navigation (5 minutes)

**One-line:** we inverted the usual question — instead of "what can quantum
compute for pipelines?", we propagated every candidate quantum improvement
through the validated engineering chain and asked: *does any operator decision
change?* Then we did the same for quantum sensing.

## Read in this order

1. `README.md` — abstract, key-results table, verdicts. (3 min)
2. `SUBMISSION.md` — the formal evidence document. (15 min)
3. `presentation-assets/chart12_pipeline.png` + `chart13_proposal.png` — the
   architecture and the proposal in two figures. (1 min)
4. `artifacts/stageG/gate-verdict.md` — the corrected sensing analysis
   (most scientifically exposed document; revised after external review).

## Verdicts in one paragraph

Quantum **computing** for hydrogen-materials chemistry: not decision-relevant
under the stated assumptions — neither passivation chemistry (validated-model
inversion) nor trap binding energies (model-dependent window + direct
measurement wins). Quantum **sensing**: conditionally supported in one narrow
niche — long-term passive monitoring where the classical failure mode is
sensor *drift*, not sensitivity (fluxgate matches NV noise floors; the
surviving quantum advantage is the drift-free absolute reference). Quantum
**optical** leak sensing: open, modest.

## Where the evidence lives

Every headline number traces to a runnable artifact:

| claim | artifact |
|---|---|
| HELPR reproduction 0.991 | `artifacts/analysis/acceptance/` |
| B31G deviation 0.012% | `artifacts/stageK/` |
| integration demo lead time 382 d | `artifacts/integration/integration_demo_result.json` |
| detection breaking point 1-10 nT/rtHz | `artifacts/integration/stress_test_noise_scan.json` |
| qBraid cloud execution, cost 0 | `artifacts/qbraid/ramsey_qbraid_job.json` |
| quantum chain: spin scan, binding, VQE | `artifacts/quantum_chain/` |
| shot-noise scaling to chemical accuracy | `artifacts/quantum_chain/vqe_shot_scaling.json` |

## What this repo is NOT

Not a hardware demonstration (simulator-verified protocols only). Not a claim
of quantum advantage (no sensitivity advantage exists — documented). Not a
production tool (research assessment). See README "Explicit non-claims".

## Repo layout for reviewers

- `src/` — engineering + quantum + integration code (all numbered constants provenance-tagged)
- `artifacts/` — evidence, one folder per stage, JSONs + reports
- `presentation-assets/` — 14 charts + presenter guide
- `inventory/qpipe/` — archived parallel-workspace quantum machinery (provenance-documented)
- `missions`-style meta files (contract, ledger, audit, negative-results) —
  the evidence trail; not required reading for the verdict.
