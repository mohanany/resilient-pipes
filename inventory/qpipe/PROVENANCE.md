# qpipe archive provenance

## Origin and purpose

- Original directory: `/home/mdeb/Downloads/pipeleakchallenge/qpipe/`
- Archive directory: `/home/mdeb/Downloads/toolbox/quantum-researcher/missions/resilient-pipes-qbraid/inventory/qpipe/`
- Copied on: 2026-12-03 UTC
- Copy method: filesystem copy of the files listed below; no git objects were copied and no git commit was created.
- Purpose: preserve parallel-workspace quantum machinery for audit and for controlled reuse in `src/quantum_chain/`.
- License/attribution: no `LICENSE` file was present in the source directory at copy time. The material is parallel-workspace project material made available by the operator for audit and reuse in this repository. It must not be treated as externally licensed open-source code unless the operator supplies a license.

## Archived file inventory

| Path | Role in qpipe | SHA-256 |
|---|---|---|
| `qpipe/chem.py` | PySCF electronic-structure constructors, SCF stabilization, DFT/HF/CCSD(T) wrappers, CASCI and frozen-SOMO active-space integrals | `be83406e7ee74487d77bd821dbc6e933848cd7807cae8c915f8d15b624b4a660` |
| `qpipe/quantum.py` | Jordan-Wigner mapping, exact sector diagonalisation, sparse-state UCCSD-VQE, hardware-circuit construction | `e204e43ead72b7f82280cb528cefc4dce28b2b16179ff720a60acf7578439177` |
| `qpipe/resources.py` | Double-factorisation/qubitisation fault-tolerant resource estimates | `fcf269e5396e42579d0ce18f3ad5abbc00cbfda4d00b903e189d9d35d52eb3e4` |
| `qpipe/trapping.py` | Hydrogen trapping/integrity decision layer (not quantum chemistry, but part of the end-to-end chain) | `b9bfc7c2f43065d3fe2d2b388e82250985fc5f3d380fe620da9dd180deda54e6` |
| `qpipe/__init__.py` | Empty package initializer | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `scripts/run_chemistry.py` | Driver for qpipe's original chemistry, VQE, and resource-estimate workflow | `853d58a4c97fb9c36d8b506a9f7c6c0aba4da2a1540a532884c957531f2e47ca` |
| `scripts/qbraid_run.py` | Measurement grouping and sampled-energy evaluation using a saved VQE circuit; optional qBraid device path | `9dae5afed7d4f7eb4a47c5e1cc96b8cbe3c2ddd3ab1f4df783e813032bc86220` |
| `scripts/run_integrity.py` | Driver for qpipe's trapping and pipeline-integrity figures/results | `1d9b4553b8c71b13c2166d342f0fc50a2a797f30409f93cf511f5d25a8cac361` |
| `results/chem_cache.json` | Cached molecular energies from prior qpipe runs; not independently reproducible provenance by itself | `f442510f1bd29e520b751adf1dc9559672f7471bf49a23113a53e5cc7851c638` |
| `results/chemistry.json` | Prior qpipe chemistry/VQE/resource summary | `1d024d94878d553c891fd64984fda6bdc0883a4daad4621e4ffeaf81bd0d5fe6` |
| `results/integrity.json` | Prior qpipe trapping/integrity summary | `fc4dc4bf7aa11e777f1acf0d717b2a6e88ee148746b3ff8bcb7785290f345512` |
| `results/vqe_ansatz.qpy` | Serialized optimised VQE circuit from the prior run | `78b60eedef3e89b3d4409c8451de7d02266eb93e075ac6126f80367563c3ed90` |
| `results/vqe_hamiltonian.json` | Jordan-Wigner Pauli Hamiltonian used by the prior sampled-energy script | `d228919dbf331a16f3279e2c70285aa0a4b26d33b87246d2f3649ce38588347c` |
| `figures/fig1_method_spread.png` | Prior method-spread figure | `daee4156c7534c9fdd202a3e84da454f579a5c24fa9d8dd9d02fade5e0783022` |
| `figures/fig2_kih_vs_blend.png` | Prior toughness-vs-blend figure | `d29f23c43028852d57c38a60d33dc46d63478dee6064993ae87977698f8c9812` |
| `figures/fig3_kih_vs_eb.png` | Prior toughness-vs-binding-energy figure | `12bd43c786c232c2b57da681c5058458d82806588abd472d3b35309f67f17794` |
| `figures/fig4_scaling.png` | Prior classical/quantum scaling figure | `9d41eac1e5b67696e46cbb941e648f0eee6968a9f1280dc01935111360cbe18e` |
| `figures/fig5_vqe.png` | Prior VQE convergence figure | `1528ee215287f98831ce66a89f6da256e6387992d911146cc8ac84187539dec4` |
| `README-excerpts.md` | Verbatim excerpts from the source README, copied for context | generated in this archive |

The source also contained `qpipe/data_mp.py`, `qpipe/data_phmsa.py`, tests, cache directories, a requirements file, and a run log. They were not copied because the operator requested the quantum package modules, scripts, JSON results, figures, serialized ansatz, and README excerpts. The full source remains at the origin path above.

## Known defects preserved for audit, not copied forward silently

1. **Incomplete/inconsistent binding-energy provenance.** qpipe has cached quantum energies and a summary table, but the decisive spin/geometry inputs were hard-coded. Its reported binding-energy table therefore does not constitute a fresh, consistently provenanced end-to-end calculation using one documented geometry, one empirically determined spin assignment, and the same active-space construction across species.
2. **Unsupported spin states and hydrogen height.** `qpipe/chem.py` hard-codes `SPIN = {"Fe2H": 7, "Fe2": 6, "H2": 0}` with a comment claiming a PBE spin scan, but no spin-scan artifact exists in `results/`. The hydrogen bridge height `1.10 Angstrom` is likewise hard-coded without a source or optimization artifact.
3. **Frozen-SOMO active space omits the open-shell orbitals.** `frozen_somo_hamiltonian` freezes the singly occupied 3d-like orbitals as a classical core and correlates only two doubly occupied plus two virtual orbitals. This makes the eight-qubit VQE test useful as a mapping check but nearly trivial as evidence about the claimed multireference problem.
4. **Fe-Fe distance provenance incomplete.** `qpipe/chem.py` uses a bcc Fe lattice constant `2.866 Angstrom` and derives the nearest-neighbour distance as `a*sqrt(3)/2 = 2.482028807246201 Angstrom`, but the constant was not tied to a primary artifact in the code. Independent web checking during this audit found NBS Circular 539 volume IV reporting alpha-Fe lattice constants clustered around `2.8664 Angstrom` at 25 C, consistent with the value, but qpipe itself did not document that source.

## Audit status

This is an evidence-preserving archive. Files under `inventory/qpipe/` are reference input, not validated project code. The replacement implementation is under `src/quantum_chain/`, and its fresh artifacts are under `artifacts/quantum_chain/`.
