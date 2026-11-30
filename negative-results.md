# Negative Results and Dead Ends

- Direct non-browser HTTP access to PHMSA pages/files returned 403 in this environment. Browser automation on the public page worked for reading links and downloading the flagged-incident ZIP.
- The annual gas transmission/gathering ZIP is large in the browser context (about 109 MB after browser-side retrieval), so it was not mirrored into the workspace during this scoping pass. It remains necessary later for exposure denominators.
- Materials Project API access now works (user-provided key stored in approved secrets location). Remaining limitation: MP contains only ideal bulk crystal entries for Fe-H, all metastable/theoretical. There are no direct entries for interstitial H trapped at defects/grain boundaries in bcc steel, so MP data seed model design but cannot parameterize hydrogen trapping by themselves.
- Pure incident-only PHMSA data is not enough for calibrated prediction of pipeline-segment risk because there are no non-incident exposure rows.
- Claiming near-term quantum advantage for tabular incident prediction is not credible from current evidence; encoding cost, small data size, strong classical baselines, and lack of demonstrated practical QML advantage all oppose it.
