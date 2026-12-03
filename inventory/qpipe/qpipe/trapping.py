"""Integrity layer: trap binding energy -> trapped H -> toughness -> decision.

Chain (all equilibrium, room-temperature, ferritic line-pipe steel):

1. Sieverts' law: lattice H in equilibrium with the H2 partial pressure of a
   blended gas stream, enhanced by crack-tip hydrostatic stress.
2. Oriani local equilibrium: trap occupancy from trap binding energy E_b.
     theta_T / (1 - theta_T) = theta_L / (1 - theta_L) * exp(E_b / kT)
3. HEDE cohesion law for an Fe grain boundary (DFT fit, Jiang & Carter 2004,
   used by Serebrinsky, Carter & Ortiz 2004):
     phi(theta)/phi(0) = 1 - 1.0467 theta + 0.1687 theta^2
4. Toughness surrogate: K_IH = K_air * (phi(theta)/phi(0))**m
   (m = 0.5 is Griffith scaling). MUST be calibrated to measured K_IH
   (e.g. GTI / Sandia data) before any engineering use.
5. Decision: compare with ASME B31.12 Option B minimum K_IH = 55 MPa*sqrt(m)
   and find the maximum H2 blend fraction that keeps K_IH above it.

Every parameter below is exposed so judges/GTI can swap in their own values.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np

KB_EV = 8.617333262e-5      # eV/K
R = 8.314462618             # J/(mol K)


@dataclass
class SteelParams:
    T: float = 298.15                 # K
    # Sieverts: x_L = A sqrt(p[MPa]) exp(-dH/RT); dH ~ 27 kJ/mol (ferritic
    # steels, review in Drexler et al.); A set so that x_L = 3e-8 H/Fe at
    # 0.1 MPa, 298 K (~3e-6 at.% for alpha-Fe, Grabke & Riecke).
    dH_sol: float = 27.0e3            # J/mol
    x_ref: float = 3.0e-8             # H/Fe at (0.1 MPa, 298.15 K)
    beta_sites: float = 6.0           # tetrahedral interstitial sites per Fe (bcc)
    V_H: float = 2.0e-6               # m^3/mol, partial molar volume of H in Fe
    sigma_y: float = 359e6            # Pa, X52 SMYS
    hydrostatic_factor: float = 3.0   # sigma_h = factor * sigma_y at crack tip
    K_air: float = 150.0              # MPa sqrt(m), toughness without H (placeholder)
    m: float = 0.5                    # cohesion -> toughness exponent (calibrate!)
    K_min_B3112: float = 55.0         # MPa sqrt(m), ASME B31.12 Option B
    line_pressure: float = 7.0        # MPa, transmission line MAOP-like

    @property
    def A_sieverts(self) -> float:
        return self.x_ref / (np.sqrt(0.1) * np.exp(-self.dH_sol / (R * 298.15)))


def lattice_occupancy(p_h2_mpa, sp: SteelParams, stressed: bool = True):
    x = sp.A_sieverts * np.sqrt(np.asarray(p_h2_mpa, float)) * np.exp(-sp.dH_sol / (R * sp.T))
    if stressed:
        x = x * np.exp(sp.hydrostatic_factor * sp.sigma_y * sp.V_H / (R * sp.T))
    return x / sp.beta_sites


def trap_occupancy(E_b_ev, theta_L, T: float):
    K = np.exp(np.asarray(E_b_ev, float) / (KB_EV * T))
    r = theta_L / (1 - theta_L) * K
    return r / (1 + r)


def cohesion_ratio(theta):
    return np.clip(1 - 1.0467 * theta + 0.1687 * theta ** 2, 1e-6, None)


def k_ih(E_b_ev, blend_fraction, sp: SteelParams = SteelParams()):
    p = np.asarray(blend_fraction, float) * sp.line_pressure
    thL = lattice_occupancy(p, sp)
    thT = trap_occupancy(E_b_ev, thL, sp.T)
    return sp.K_air * cohesion_ratio(thT) ** sp.m


def max_blend_fraction(E_b_ev, sp: SteelParams = SteelParams(), grid=None):
    """Largest H2 blend fraction with K_IH >= B31.12 Option B minimum."""
    grid = np.linspace(0, 1, 2001) if grid is None else grid
    ok = k_ih(E_b_ev, grid, sp) >= sp.K_min_B3112
    if ok.all():
        return 1.0
    if not ok[1]:
        return 0.0
    return float(grid[np.argmin(ok) - 1])


def propagate(E_b_samples, blend_fraction, sp: SteelParams = SteelParams()):
    """Monte Carlo: distribution of K_IH and max blend for sampled E_b."""
    E = np.asarray(E_b_samples, float)
    K = np.array([k_ih(e, blend_fraction, sp) for e in E])
    fmax = np.array([max_blend_fraction(e, sp) for e in E])
    return K, fmax


def required_accuracy(E_b_nominal: float, blend_fraction: float = 0.2,
                      target_sigma_K: float = 5.0, sp: SteelParams = SteelParams()):
    """1-sigma error on E_b (eV) allowed if K_IH must be known to
    +/- target_sigma_K (MPa sqrt m), from the local slope dK/dE_b."""
    h = 1e-4
    dK = (k_ih(E_b_nominal + h, blend_fraction, sp) - k_ih(E_b_nominal - h, blend_fraction, sp)) / (2 * h)
    return float(target_sigma_K / abs(dK)), float(dK)
