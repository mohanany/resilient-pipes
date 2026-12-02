# Stage A equation sheet (IN PROGRESS)

Rule: every entry carries value, units, source page/location, provenance class. Unread = UNKNOWN.

## 1. Somerday et al. 2013, Acta Materialia 61(16):6153-6170 — READ from full PDF (papers/j.actamat.2013.07.001.pdf)

### Model structure (verified from paper text)
1. Before acceleration onset: oxygen adsorbed on new crack-tip surface; H uptake limited
   by extent of adsorbed oxygen; coverage set by BALANCE between rate of new surface
   creation (inert da/dN per cycle) and diffusion-limited O2 transport through crack channel.
2. Crack growth increments equal measured inert da/dN; blunting/resharpening mechanism.
3. Mass balance: adsorbed oxygen = oxygen flux through crack channel to crack tip,
   per load cycle.
4. RESULT: analytical expression for critical inert crack growth rate (da/dN)f_crit
   required to keep oxygen coverage below passivation level z_crit (Eq. 1 in paper).
   Depends on: O2 concentration in H2, load cycle frequency, load ratio R.
   Second independent threshold: Kmax must exceed K_T^max for HE activation
   (stress-driven; intergranular crack path).
5. Material: X52 ERW pipe, OD 324 mm, ferrite-pearlite, pearlite volume fraction 7-10%
   (point counting, same plane as Fig. 1).
6. Testing per ASTM E647-05, compact tension specimens, H2 21 MPa,
   O2 content 10-1000 vppm, frequencies and R varied.

### Parameter values — FULLY EXTRACTED from Appendix A (read visually from rendered PDF pages 13-15, 2026-12-01)

All appendix constants pinned. Eq. numbers refer to the paper's appendix.

| Symbol | Value | Units | Source |
|---|---|---|---|
| nu (Poisson ratio, X52) | 0.3 | — | p.15, "for the X52 steel" |
| E (elastic modulus) | 200 | GPa | same |
| sigma_0 (yield strength) | 430 | MPa | same (paper rounds supplier 429) |
| R_g T | 8.314 x 295 | J/mol | p.15 item 2 |
| D x p_tot | 7.6 | Pa m^2/s | p.15 item 3 — pressure-independent product (ideal gas) |
| D at 0.1 MPa | 7.6e-5 | m^2/s | Eq. (A2): D = 7.6e-6 / p_tot[MPa], refs [35,36] |
| theta_O (O density in close-packed FeO layer) | 1.5e-5 | mol/m^2 | p.15 item 4 |
| z_pass (layers in passivating film) | 6 | — | FITTING PARAMETER, calibrated from FCG18 |
| t_d characteristic diffusion time | 47 | s | Eq. (A1): (a*)^2/(pi^2 D), a*=13 mm, 21 MPa |
| sticking-coefficient argument | ~1e4 monolayers/s at 1 vppm, 21 MPa | — | justifies infinite-sink n(0)=0 |

### Model equations (verified visually, pages 14-15)
- (A1)  t_d = (a*)^2 / (pi^2 D)
- (A3)  J = D (n(a*) - n(0)) / a*          Fick first law, steady state
- (A5)  n(a*) = chi p_tot / (R_g T)        chi = O2 volume fraction
- (A7)  dn_Omax = D n(a*)/a* h B dt        oxygen delivered per cycle (n(0)=0)
- (A8)  dn_pass = z_pass theta_O B pi da   oxygen needed to passivate per cycle
- (A10) da/dt|crit = D n(a*) h / (pi a* z_pass theta_O)
- (A12) h = 0.6(1-nu^2)(sigma_0/E)(Kmax/sigma_0)^2   CTOD at max load, elastic-plastic
- (A14) (da)f|crit = [0.3 chi D p_tot (1-nu^2) / (pi z_pass theta_O R_g T E sigma_0)]
                     x (dK / (sqrt(a*) (1-R)))^2
- (A15) same with C = dK/sqrt(a*)
- (A16) NUMERIC FORM: (da/dN) f|crit = 2.1e-4 (chi/z_pass) (C/(1-R))^2   mm/cycle

### SELF-CHECK of the 2.1e-4 prefactor (computed 2026-12-01)
Plugging the table constants into the (A14) prefactor in SI gives 2.09e-19 m/(Pa^2 s);
converting (A16)'s 2.1e-4 mm/(MPa^2 s) to the same units gives 2.1e-19 m/(Pa^2 s).
MATCH within rounding — the numeric form is internally consistent with the constants.

### C = dK/sqrt(a*) parameter (RESOLVES the earlier "150 MPa" mystery)
- C is approximately constant for a* up to 10 mm; average value 150 MPa, varies <20%
  over the crack-length interval; beyond a* = 10 mm can reach 250 MPa.
- The garbled "150" column in the extracted table is C in MPa, NOT pressure. RESOLVED.

### Table A1 — full verified values (z_pass = 6, f = 10 Hz unless noted)
| Test | chi (vppm) | R | C (MPa) | critical da/dN (mm/cycle) |
|---|---|---|---|---|
| FCG9  | <0.5 | 0.1 | 150 | <4.8e-8 |
| FCG17 | 10   | 0.1 | 150 | 9.7e-7 |
| FCG18 | 100  | 0.1 | 150 | 1.0e-5  <- CALIBRATION POINT (footnote a: set at experimental value to calculate z_pass) |
| FCG19 | 1000 | 0.1 | 150 | 9.7e-5 |
| FCG21 | 1000 | 0.5 | 150 | 3.1e-4 |
| FCG21 | 1000 | 0.5 | 250 | 8.7e-4 |

Internal consistency checks PASS: FCG19/FCG17 ratio = 100 exactly (linear in chi);
FCG21/FCG19 R-scaling: 9.7e-5 x (0.9/0.5)^2 = 3.14e-4 vs tabulated 3.1e-4.
z_pass = 6 was calibrated ONLY on FCG18, then used to predict all other rows —
the other four rows are genuine predictions and are the Stage D acceptance targets.
- KEY TENSION DOCUMENTED IN LITERATURE ITSELF: z_pass = 6 layers as fit parameter
  (Somerday 2013) vs DFT finding that 1/10 monolayer suffices to block H adsorption
  (S2 p.14). Factor ~60 discrepancy in the central passivation quantity. This is the
  candidate target for quantum-reducible uncertainty — IF Stage E shows the engineering
  output is sensitive to it.

### Appendix extraction round 2 (verified from paper PDF, tables/appendix)
- Mass balance foundation (OSTI 1364794 + paper): oxygen delivered to crack tip
  (flux x channel height x cycle time) = oxygen adsorbed on crack tip
  (S x coverage x pi x crack advance). S RESOLVED 2026-12-01: it is theta_O = 1.5e-5
  mol/m^2 (density of oxygen atoms in close-packed FeO layer, p.15 item 4).
- Table A2 — PREDICTED critical frequencies (model output, verified numbers):
  test FCG20, inert da/dN = 7e-5 mm/cycle:
  | v (vppm O2) | R | critical f (Hz) |
  | 10 | 0.1 | 0.14 |
  | 100 | 0.1 | 1.4 |
  | 1000 | 0.1 | (row present, value garbled — expect ~14 from linear scaling) |
  Linear scaling of f_crit with O2 content is the model's signature prediction.
  => These are the Stage D acceptance targets: model must reproduce critical
     frequencies within digitization scatter of Fig. 10b comparison.
  NOTE: the "150" column RESOLVED 2026-12-01: it is C = dK/sqrt(a*) in MPa,
  the crack-length-normalized driving force (see Table A1 section above).
- Inert da/dN at onset regime: 1.0e-5 mm/cycle (cf. Fig. 6).
- Crack channel height h: between 1e-4 and 1e-2 m (alternative passivation param h*S).
- TWO model variants exist in paper: A.1 static channel, A.2 dynamic crack opening.
  Paper states comparing them is limited BECAUSE z_pass is a fitting parameter —
  documented model-form uncertainty, directly relevant to Stage D fidelity choices.
- Diffusivity D RESOLVED 2026-12-01: D = 7.6e-6/p_tot[MPa] m^2/s (Eq. A2); the
  product D x p_tot = 7.6 Pa m^2/s is pressure-independent and is what enters the model.
- Assumptions verified: O2 adsorption rate-limited by diffusion in crack channel;
  steady-state pO2 profile; pO2 = 0 at crack tip; lamellar flow justified by low
  Reynolds number; turbulence neglected (would accelerate transport — conservative
  direction for passivation).

## 2. Staykov et al. 2014, Int. J. Quantum Chem. 114(10):626-635 — READ from full PDF

### DFT results on Fe(100) (verified values)
| Quantity | Value | Notes |
|---|---|---|
| H2 chemisorption stabilization on clean Fe(100) | 0.08 eV | w.r.t. free H2 molecule |
| H2 dissociation activation barrier, clean Fe(100) | 0.1 eV | transition state |
| H2 dissociation activation barrier, Fe(100) + preadsorbed O | 0.6 eV | SAME slide ambiguity RESOLVED: paper text confirms 0.1 clean / 0.6 with O |
| CO dissociation barrier on Fe | 1.5 eV | CO inhibits H2 dissociation by similar mechanism to O2 |
| CH4 dissociation barrier | 0.8 eV at 2.0 Å | CH4 traces have NO effect on H2 dissociation |
| Attractive force at 2.0 Å above surface: O2 vs H2 | -2.00 vs -0.85/-0.18 eV/Å | explains O2 winning sites |
| H atoms: no subsurface migration observed in MD interval | — | first-principles MD, timestep 0.5 fs x 1000 steps |
| Vacuum slab | 10 Å | model detail |
| DFT functional | UNKNOWN — not yet extracted from methods section | MUST be pinned before comparison |

### Consequence for quantum targeting (verified chain)
The controlling electronic-structure quantity in the passivation model is the H2
dissociation barrier as a function of oxygen coverage — a quantity computed classically
at DFT level with values 0.1 -> 0.6 eV. The 0.5 eV shift is the inhibition mechanism.
Whether DFT error in this quantity exceeds its engineering significance is the Stage F
question, decided only after Stage E sensitivity.

## 3. Quantum-corrosion resource facts (verified 2026-12-01, kept from previous version)
Nguyen 2026: Mg corrosion cells need 2292-38598 logical qubits, (1.04-1962)e13 T-gates
for one qubitized QPE shot, first quantization plane waves, excluding state prep.
Gujarati 2023 (arXiv 2203.07536v3, verified from full PDF — correct arXiv ID confirmed
via API query; an earlier guessed ID was wrong and discarded):

- Workflow: DFT periodic calculation -> two automated active-space selection methods
  (Density Difference DD; DD+Natural Orbitals) -> active-space solver (VQE/qUCCSD,
  entanglement forging, quantum circuit compression QCC) -> circuit simplification
  technique reducing qubits/gates/depth -> IBM quantum hardware.
- Application: water dissociation step in Mg corrosion. Reactant/product ground-state
  energies computed; hardware results statistically compatible with noiseless classical
  simulation for (2e,2o) active space with QCC 2-Pauli-string ansatz.
- Active spaces: (2e,2o) = 2 qubits (EF); (10e,10o) = 20 JW / 18 P2QR qubits,
  k-point meshes 1x1 to 4x4x1.
- CRITICAL LIMITATION, verified verbatim: "we did not calculate activation energies
  in this study" — transition states left to future work. Our passivation target
  (H2 dissociation barrier vs O coverage on Fe) IS an activation barrier, i.e. the
  hardest part was NOT demonstrated. Stage F must treat barrier computation on
  transition-metal surfaces as undemonstrated, not as established capability.
- Reference DFT barrier values for H2O on Mg (Williams et al [15], cited):
  1.31 eV single molecule, 1.06 eV concerted — method comparison anchors only.
