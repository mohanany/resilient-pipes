# Literature Map — resilient-pipes-qbraid

- Retrieval date: 2026-11-30
- Scope: hydrogen embrittlement of pipeline steels, corrosion ML, quantum algorithms for iron-containing materials, quantum magnetometry for inspection, and evidence caution for quantum machine learning.
- Purpose: decide which hackathon solution architectures are credible, not to produce an exhaustive systematic review.

## Framing questions

1. What physical failure modes matter for hydrogen/corrosion degradation of pipeline steels?
2. What can PHMSA incident data support directly?
3. Where can quantum computing plausibly add value beyond classical computation?
4. Where are quantum claims currently weak or hype-prone?
5. What sensing technologies could integrate with integrity-management workflows?

## High-confidence established facts

- Hydrogen embrittlement reduces ductility, fracture toughness, and fatigue resistance of pipeline carbon steels. The 2025 SRNL/OSTI review covers Grade B, X52, X65, X70, X80, and X100 and emphasizes that test environment matters.
- NIST's X70 blended-hydrogen study observed reduced fracture toughness in high-pressure hydrogen gas, while reporting fracture/fatigue behavior within ASME B31.12 acceptable bounds for that tested material/setup.
- Classical atomistic/machine-learning interatomic potentials for Fe-H are advancing rapidly and are a strong baseline. A 2025 Communications Materials paper reports DFT-accuracy for defects, hydrogen segregation, dislocation emission, twinning, crack initiation, and propagation in alpha-Fe using an MLIP.
- Quantum chemistry is scientifically relevant because hydrogen uptake/trapping and surface electrochemistry are electronic-structure problems. This relevance is not, by itself, evidence of near-term quantum advantage.

## Paper cards and exact support

### Bauer, Bravyi, Motta, Chan — quantum algorithms review

- Citation: “Quantum algorithms for quantum chemistry and quantum materials science,” Chemical Reviews 120, 12685–12717 (2020); arXiv:2001.03685v2.
- Evidence type: review.
- Relevance: high for framing.
- Checked: abstract and introductory discussion.
- What it supports: quantum computers are promising for quantum systems, but one cannot expect arbitrary simulations to be sped up; target problems must be selected carefully.
- Limit: 2020 snapshot; must be combined with newer hardware/algorithm evidence.

### Yamamoto et al. — periodic hydrogen chain and iron crystals on hardware

- Citation: “Quantum hardware calculations of periodic systems with partition-measurement symmetry verification: simplified models of hydrogen chain and iron crystals,” arXiv:2109.08401v4; Phys. Rev. Research 4, 033110 (2022).
- Evidence type: hardware experiment plus simplified models.
- Relevance: high as proof that periodic iron systems are a legitimate quantum-computing target.
- Checked: abstract, methods fragments, conclusion.
- What it supports: 2-qubit/1-parameter simplified iron models were run; SPAM+PMSV improved estimates; correlation energies agreed with state-vector simulations within about 5 kJ/mol for the simplified setup.
- Critical limit: not a realistic steel, defect, hydrogen-trapping, or corrosion model; the authors frame it as a starting point requiring rollback of simplifications.

### Christopoulou et al. — nitrogen activation/dissociation on iron clusters/surfaces

- Citation: arXiv:2310.10478v1; published PCCP 2024, DOI 10.1039/D3CP05167F.
- Evidence type: hybrid quantum-classical workflow proof of concept.
- Relevance: high as a template for localized active-space chemistry at metal surfaces.
- Checked: abstract and conclusion.
- What it supports: small active spaces can sometimes decouple Fe-3d correlation from adsorbate bonding orbitals; VQE/emulator/hardware results can track selected relative energies.
- Critical limit: best cluster results were about 12 mHa, roughly 7× worse than chemical accuracy; authors explicitly state results do not yet prove quantum advantage.

### Staros et al. — bulk FeO direction, 2026 preprint

- Citation: “Towards Quantum Computation of Bulk FeO,” arXiv:2610.36268v1.
- Evidence type: preprint, classical exact diagonalization + VQE + SQD.
- Relevance: current signal for near-term algorithm choice.
- Checked: abstract, introduction, conclusion.
- What it supports: raw VQE did not reach chemical accuracy for FeO/Fe2O2 model Hamiltonians, but SQD with connectivity shells recovered exact ground energies for these small models with limited quantum resources.
- Critical limit: FeO molecular low-energy models are not Fe-H in steel; scaling to solids requires hundreds/thousands of k-points and further reduced models. Preprint not yet peer-reviewed.

### Zhou et al. — NV-diamond imaging of steel damage

- Citation: “Imaging damage in steel using a diamond magnetometer,” arXiv:2011.02459v1.
- Evidence type: laboratory hardware demonstration.
- Relevance: high for quantum-sensing lane.
- Checked: abstract, introduction, conclusion.
- What it supports: contactless detection/reconstruction of damage profiles in steel using NV-center diamond magnetometry; spatial resolution about 1 mm parallel and 0.1 mm perpendicular; lift-off up to 3 mm on 316 stainless steel in the demonstrated setup; works through non-magnetic covering.
- Critical limit: lab demonstration, not qualified inline pipeline inspection; does not solve inversion/geometry/background problems automatically.

### Hasan, Torres, Krasnok — quantum magnetometers for infrastructure, 2026 review

- Citation: “Quantum Magnetometers for Infrastructure Inspection and Monitoring,” arXiv:2604.03288v1.
- Evidence type: review preprint.
- Relevance: current field map.
- Checked: abstract, introduction, conclusion.
- What it supports: OPMs are strongest for low-frequency phase-referenced induction measurements; NV receivers are strongest for near-surface stray-field mapping/vector/gradient measurements; adoption depends on repeatability, geometry control, calibration, background rejection, and validation more than best-case sensitivity.
- Critical limit: review preprint; broad infrastructure scope, not pipeline-specific qualification.

### Ohaeri, Eduok, Szpunar — hydrogen degradation review

- Citation: “Hydrogen related degradation in pipeline steel: A review,” International Journal of Hydrogen Energy 43(31), 14584–14617 (2018), DOI 10.1016/j.ijhydene.2018.06.064.
- Evidence type: review.
- Relevance: foundational failure mechanisms.
- Checked: bibliographic record and abstract snippets, not full text.
- What it supports: hydrogen from corrosion/cathodic protection can drive HIC/SOHIC/SSCC and degradation; multiple experimental methods exist for studying hydrogen damage.
- Critical limit: not yet deep-read in this mission; use as background rather than precise quantitative support.

### Coelho et al. — ML for corrosion prediction review

- Citation: “Reviewing machine learning of corrosion prediction in a data-oriented perspective,” npj Materials Degradation 6 (2022), DOI 10.1038/s41529-022-00218-4.
- Evidence type: open-access review plus public reproduction repository.
- Relevance: classical baseline lane.
- Checked: official Nature page abstract and methods summary.
- What it supports: corrosion ML literature spans atmospheric/pitting/other corrosion, uses ANN/RF/SVM and comparable performance metrics; authors created a database and discuss research gaps.
- Critical limit: general corrosion, not necessarily hydrogen-blended pipeline steel.

### Harris and Somerday — 2025 mechanical properties review

- Citation: “Hydrogen embrittlement of steels: Mechanical properties in gaseous hydrogen,” International Materials Reviews (2025), DOI 10.1177/09506608251338698.
- Evidence type: review.
- Relevance: current mechanical baseline.
- Checked: OpenAlex abstract only.
- What it supports: hydrogen embrittlement management is an active engineering problem for steels used in pressure boundaries.
- Critical limit: not full-text audited here.

### Ito et al. — Fe-H machine-learning interatomic potential, 2025

- Citation: “Machine learning interatomic potential reveals hydrogen embrittlement origins at general grain boundaries in α-iron,” Communications Materials (published online 2025-12-26).
- Evidence type: computational materials paper.
- Relevance: strongest classical atomistic comparator found in this scan.
- Checked: official Nature abstract page.
- What it supports: MLIP can reproduce DFT results for lattice defects, hydrogen segregation at general grain boundaries, dislocation emission, twinning, and crack initiation/propagation in large-scale MD.
- Critical limit: still model/simulation evidence; not a pipeline incident predictor.

## Conflicts and tensions

- Quantum chemistry is the most scientifically defensible quantum-computing lane, but current hardware demonstrations are too simplified to predict real pipeline steel degradation end-to-end.
- QML on PHMSA incidents is easiest to prototype but least defensible as quantum advantage; current evidence does not show consistent empirical quantum utility for classical tabular/health-like datasets, and the same skepticism applies here.
- Quantum sensing has the clearest physical measurement value but is not a hackathon software prototype unless the deliverable is a validated concept/benchmark design rather than hardware.
- PHMSA hydrogen-stress reports are extremely sparse, while the physical risk of hydrogen blending is important. This is not a contradiction: it is a measurement/exposure/novel-regime problem and motivates physics-informed extrapolation.

## Current conclusion for solution design

The strongest credible architecture is not “replace classical integrity management with quantum computing.” It is a hybrid integrity workflow:

1. classical exposure-normalized risk baseline using PHMSA incidents + annual reports + operator/asset attributes;
2. physics-informed hydrogen/corrosion feature layer using literature and, where available, Materials Project/atomistic data;
3. a small quantum-chemistry proof-of-concept that targets a narrowly defined Fe-H adsorption/trapping active-space quantity and compares against exact classical diagonalization/DFT-derived references;
4. explicit quantum-sensing validation lane as a measurement roadmap, not as a substitute for predictive software.

## Missing evidence / next searches

- Full-text deep read of Ohaeri 2018 and Harris 2025 for quantitative grade-specific hydrogen degradation data.
- Materials Project API audit once a key is available.
- HyBlend/NREL current public datasets or reports on hydrogen blending and pipeline compatibility.
- Pipeline-specific comparison of quantum magnetometry against Hall/MFL sensor baselines under identical geometry.

## Freshness supplement — 2026-11-30 web scan

These items were found in a final current-literature search and are not yet full-text audited. They strengthen the classical-baseline warning:

- “Integrity assessment of hydrogen-blended natural gas pipelines with realistic corrosion: A refined finite element modeling method based on 3D scanning,” *Journal of Pipeline Science and Engineering* (2026), DOI 10.1016/j.jpse.2026.100635. Abstract reports an engineering-scale X52 framework combining 3D corrosion morphology with nonlinear FEA; it does not explicitly model microscopic hydrogen diffusion/trapping. This is exactly the kind of engineering baseline the hackathon asks us to improve or complement.
- “Coupled hydrogen-corrosion degradation in hydrogen-blended natural gas pipelines: A critical review,” *Renewable and Sustainable Energy Reviews* (2026), DOI 10.1016/j.rser.2026.117489. Relevant current review lead; not yet inspected.
- “Research Progress and Challenges of Hydrogen Embrittlement in Hydrogen Pipeline Steels: A Comprehensive Review,” *Metals* 16(7):818 (2026). Abstract emphasizes multi-field coupling, lab-to-field translation, multi-scale fracture, and incomplete AI-based integrity assessment tools.
- A 2026 SSRN preprint reports hydrogen-assisted fatigue crack growth experiments in vintage pipeline steels and a classical ML framework; it reports stronger grade-dependent degradation for X70 than X52. Preprint status means it is useful as a lead, not settled evidence.

Conclusion update: current 2026 literature is actively advancing classical FEM and ML integrity assessment. Therefore the quantum component must be framed as a validated microscopic parameter generator or sensing/validation roadmap, not as a replacement for engineering assessment.


## Materials Project live scan — 2026-11-30 (primary data, database 2026.09.28)

Direct API scan results:

| material_id | formula | spacegroup | E above hull (eV) | stable | ordering | note |
|---|---|---|---|---|---|---|
| mp-aaaaaaan | Fe | Im-3m | 0.0 | yes | FM | alpha-Fe reference (legacy mp-13); density ~7.9; rich endpoints incl. surface_properties, grain_boundaries, elasticity |
| mp-aaacfksr | FeH | Fm-3m | +0.058 | no | Unknown | rocksalt-type, min Fe-H 1.90 A; closest Fe-H to hull |
| mp-aaacfyaf | FeH3 | Pm-3m | +0.181 | no | FM | high-pressure-type hydride |
| mp-aaacjlod | FeH4 | P2_1/m | +0.242 | no | NM | |
| mp-aaacjmiu | FeH3 | Pm-3n | +0.326 | no | FM | |
| mp-aaacdzuc | Fe3H | P6_3/mmc | +0.600 | no | FM | |
| mp-aaacpjxn | Fe3H | I4/mmm | +0.603 | no | FM | |

Key scientific reading:

- ALL Fe-H compounds in MP are metastable at 0 K DFT reference: they decompose toward Fe + H2. This is consistent with the metallurgical reality that hydrogen in pipeline steel exists as dissolved interstitial atoms and trapped H at defects — not as stable bulk hydride phases at ambient conditions.
- Consequence for mission design: MP entries are geometry/energetics references (e.g., FeH rocksalt at +0.058 eV/atom gives a DFT benchmark for Fe-H bonding), but the hydrogen-trapping quantities needed for embrittlement modeling require custom defect/interstitial supercell calculations, not off-the-shelf MP entries.
- Useful MP assets for later: alpha-Fe has surface_properties, grain_boundaries, elasticity, bandstructure, dos, charge_density endpoints available — these can seed classical reference data and validation for the quantum-chemistry lane.

## Access status of key papers (OpenAlex lookup, 2026-12-01)

| Paper | DOI | Access |
|---|---|---|
| Somerday, Sofronis, Nibur, San Marchi, Kirchheim. Elucidating the variables affecting accelerated fatigue crack growth of steels in hydrogen gas with low oxygen concentrations. Acta Materialia 61(16), 6153-6170 (2013) | 10.1016/j.actamat.2013.07.001 | closed; OSTI record 1069037 has no full text |
| Staykov, Yamabe, Somerday. Effect of hydrogen gas impurities on the hydrogen dissociation on iron surface. Int. J. Quantum Chem. 114(10), 626-635 (2014) | 10.1002/qua.24633 | closed |
| Ohaeri, Eduok, Szpunar. Hydrogen related degradation in pipeline steel: A review. Int. J. Hydrogen Energy 43(31), 14584-14617 (2018) | 10.1016/j.ijhydene.2018.06.064 | closed |
| San Marchi et al., ASME PVP2019-93803 (master design curves) | not resolved by OpenAlex | unknown; title not verified |
| Gujarati et al. Quantum computation of reactions on surfaces using local embedding. npj Quantum Inf. 9, 88 (2023) | 10.1038/s41534-023-00753-1 | open |
| Nguyen et al. Quantum computing for corrosion simulation: workflow and resource analysis. npj Quantum Inf. 12, 27 (2026) | 10.1038/s41534-025-01171-1 | open |
| Bauer, Bravyi, Motta, Chan. Quantum Algorithms for Quantum Chemistry and Quantum Materials Science. Chem. Rev. 120(22), 12685-12717 (2020) | 10.1021/acs.chemrev.9b00829 | open (arXiv 2001.03685) |
| Coelho et al. Reviewing machine learning of corrosion prediction in a data-oriented perspective. npj Mater. Degrad. 6, 8 (2022) | 10.1038/s41529-022-00218-4 | open |
