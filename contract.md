# Mission Contract

- Mission slug: resilient-pipes-qbraid
- Date: 2026-11-30
- Requester/user intent: study the qBraid “Resilient pipes” challenge and available data, then assess credible solution routes.
- Mission type: mixed literature / computation / challenge scoping

## Object

Assess how a hackathon team can build a credible quantum or quantum-enhanced proposal for predicting corrosion or fracture-toughness degradation of steel natural-gas pipelines, with explicit classical baseline and pipeline integrity-management integration.

## Assumptions

- The challenge brief in `projects/qbraidchallenge/qbraidchallenge.md` is the controlling requirements source.
- Public PHMSA incident and annual-report pages are acceptable data sources.
- No paid qBraid/QPU/GPU use is approved in this scoping mission.
- ~~Materials Project detailed API access is not currently configured.~~ RESOLVED 2026-11-30: user provided key; stored mode-600 in approved secrets location; live scan succeeded.

## Target output

An evidence-backed scoping assessment: data limitations, current literature/platform state, feasible solution architectures, recommended next experiments, and explicit non-credible claims to avoid.

## Acceptance criteria

- Use current primary or official sources where possible.
- Inspect PHMSA data directly rather than relying only on the challenge summary.
- Distinguish incident-only data from exposure/denominator data.
- Do not claim quantum advantage without specifying baseline, input model, cost, and validation route.
- Record artifacts and negative evidence.

## Explicit exclusions / constraints

- No paid cloud/hardware jobs.
- No final hackathon implementation yet.
- No exhaustive systematic review; this is a scoped currency and feasibility scan.

## Compute and cost permissions

- Local CPU allowed: yes
- Browser/cloud allowed: yes, read-only public-data retrieval and qBraid device metadata only
- Paid credits/hardware allowed: no

## Ambiguities requiring user decision

- Which track to prioritize for the hackathon prototype: physics-informed risk model, quantum chemistry microsimulation, quantum sensing concept, or a hybrid.
- ~~Whether a Materials Project API key is available elsewhere.~~ RESOLVED: yes, working as of 2026-11-30.
- Whether the team wants benchmark-grade prototype work or slide/concept-first work.

## Initial evidence plan

1. Inspect the challenge brief.
2. Retrieve and scan PHMSA flagged incident data.
3. Check current quantum chemistry, quantum sensing, hydrogen embrittlement, and QML evidence.
4. Check qBraid device metadata without submitting jobs.
5. Produce scoped recommendation and audit it.
