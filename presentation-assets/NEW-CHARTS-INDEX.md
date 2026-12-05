# New presentation assets (2026-12-03) — captions & evidence sources

## chart12_pipeline.png — THE PIPELINE (start here)
Full evidence-gated pipeline: evidence base -> material state -> validated engineering
chain (HELPR 0.991 reproduction, B31G 0.012%) -> decision-relevance inversion (Gates A/B)
-> two quantum verdicts: computing REFUTED, sensing CONDITIONALLY SUPPORTED.
Use as the opening architecture slide.

## chart8_integration_demo.png — sensor-to-decision, headline result
Crack depth vs days in service (100% H2, R=0.5, 200 bar — hostile storage scenario,
Sandia reference pipe OD 324mm / wall 12.7mm). Median detection at day ~X with
382-day median lead time vs 90-day intervention requirement. Monte-Carlo validated.
Source: artifacts/integration/integration_demo_result.json (4,096 trials).
KEY NUMBER FOR SLIDES: lead time 382 days = 4.2x the requirement.

## chart9_detection_stats.png — detection statistics
P(detection before depth thresholds) bars + P(detect before failure) + lead-time margin.
Noise floor sigma = 164 pT/sqrtHz is the IDEALIZED qubit primitive only; realistic device floors and the measured breaking point are in chart14_stress_test.png.

## chart10_qbraid_cloud.png — first cloud quantum execution of the project
qBraid qir-sv simulator, Ramsey fringe, 10 scan points x 2000 shots, cost 0.0 credits.
Cloud-vs-ideal max deviation 0.0055, all within tolerance 0.02. Job IDs in
artifacts/qbraid/ramsey_qbraid_job.json. Proof the quantum stack runs on real cloud infra.

## chart11_spin_scan.png — IN PROGRESS (chemistry still computing)
Will show ground spin states of Fe2H/Fe2 identified from actual UKS/PBE calculations —
the provenance artifact qpipe never had (they hard-coded spins). Regenerate with:
  python3 presentation-assets/make_new_charts.py  (after artifacts/quantum_chain completes)

## Existing charts 1-7 (already in this folder)
o2 refutation, timescale compression, DD verdict, passive niche, trap window,
HELPR validation, B31G validated — see SUMMARY.md.

## Suggested slide order
1. chart12 pipeline -> 2. chart6 HELPR validation -> 3. chart7 B31G -> 4. chart1 o2 refutation
-> 5. chart5 trap window -> 6. chart3 DD verdict -> 7. chart8 integration demo
-> 8. chart9 detection stats -> 9. chart10 qBraid cloud -> 10. chart4 passive niche (roadmap)
