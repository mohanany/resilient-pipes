"""Oxygen-passivation model for hydrogen-accelerated fatigue crack growth.

Implements the model of Somerday, Sofronis, Nibur, San Marchi & Kirchheim,
"Elucidating the variables affecting accelerated fatigue crack growth of steels
in hydrogen gas with low oxygen concentrations", Acta Materialia 61(16)
(2013) 6153-6170, DOI 10.1016/j.actamat.2013.07.001 — Appendix A, model variant
A.1 (constant crack opening), as read visually from the rendered PDF pages 13-15
(see artifacts/stageA/equation-sheet.md for the extraction record).

Physical picture: during inert-environment fatigue cycling, oxygen transported
by diffusion through the crack channel adsorbs on the freshly created crack-tip
surface and blocks hydrogen uptake. Hydrogen-accelerated growth activates when
the rate of new surface creation outpaces oxygen delivery, i.e. when the inert
crack growth increment per cycle exceeds the critical value of Eq. (A14)/(A16).
A second, independent requirement (Kmax above the stress-driven threshold) is
NOT part of this module.

Key honesty constraints carried over from the paper:
  - z_pass (oxygen layers needed to passivate) is a FITTING PARAMETER in the
    original work, calibrated on a single test (FCG18). It is not a measured
    or first-principles quantity. Every use of this module must treat z_pass
    as uncertain input, never as a constant of nature.
  - Model variant A.1 assumes constant crack-channel height during the cycle
    (square waveform idealization); variant A.2 (dynamic opening) exists in
    the paper and is not implemented here.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

# --- Constants, all from Somerday et al. 2013, Appendix A p.15 items 1-4 ---
# Each value is STANDARD provenance (published paper, primary source).
POISSON_RATIO_X52 = 0.3             # nu, "for the X52 steel"
ELASTIC_MODULUS_PA = 200e9          # E = 200 GPa
YIELD_STRENGTH_PA = 430e6           # sigma_0 = 430 MPa
GAS_THERMAL_ENERGY_J_MOL = 8.314 * 295.0   # R_g T at room temperature
O2_DIFFUSIVITY_PRESSURE_PRODUCT = 7.6      # D x p_tot, Pa m^2/s (pressure-independent)
OXYGEN_LAYER_DENSITY_MOL_M2 = 1.5e-5       # theta_O, close-packed FeO layer

# Numeric prefactor of the paper's simplified Eq. (A16), mm/(MPa^2 s).
# Verified 2026-12-01: recomputation from the constants above in SI gives
# 2.09e-19 m/(Pa^2 s) = 2.09e-4 mm/(MPa^2 s), matching the published 2.1e-4
# within rounding (see equation-sheet.md self-check).
A16_PREFACTOR_PUBLISHED = 2.1e-4

# CTOD relation constants, Eq. (A12): h = 0.6(1-nu^2)(sigma0/E)(Kmax/sigma0)^2
CTOD_COEFFICIENT = 0.6


def si_prefactor() -> float:
    """Prefactor of Eq. (A14) in SI units, m/(Pa^2 s), computed from constants.

    (da*f)|crit = prefactor_SI * (chi/z_pass) * (C_Pa/(1-R))^2   [m/s]
    """
    numerator = 0.3 * O2_DIFFUSIVITY_PRESSURE_PRODUCT * (1.0 - POISSON_RATIO_X52**2)
    denominator = (
        math.pi
        * OXYGEN_LAYER_DENSITY_MOL_M2
        * GAS_THERMAL_ENERGY_J_MOL
        * ELASTIC_MODULUS_PA
        * YIELD_STRENGTH_PA
    )
    return numerator / denominator


@dataclass
class PassivationModel:
    """Somerday et al. 2013 critical crack-growth-increment model (variant A.1).

    Parameters
    ----------
    z_pass : float
        Number of dense-packed oxygen layers required to passivate the crack
        tip surface. FITTING PARAMETER in the source paper (calibrated to 6
        on test FCG18); must be supplied explicitly, there is no default.
    """

    z_pass: float

    def critical_rate_m_per_s(
        self,
        oxygen_fraction: float,
        r_ratio: float,
        c_parameter_pa: float,
    ) -> float:
        """Critical (da/dN)*f product in m/s, Eq. (A14) in SI units.

        Parameters
        ----------
        oxygen_fraction : float
            Oxygen volume fraction in the bulk hydrogen gas (chi). NOTE: this is
            a fraction, not vppm — 100 vppm = 1e-4.
        r_ratio : float
            Load ratio R = Kmin/Kmax of the fatigue cycle.
        c_parameter_pa : float
            C = dK/sqrt(a*) in Pa — the crack-length-normalized driving force.
            In the paper's X52 tests C is approximately 150 MPa for a* < 10 mm.
        """
        if not 0.0 <= r_ratio < 1.0:
            raise ValueError("r_ratio must be in [0, 1)")
        if oxygen_fraction < 0.0:
            raise ValueError("oxygen_fraction cannot be negative")
        if c_parameter_pa <= 0.0:
            raise ValueError("c_parameter must be positive")
        driving = (c_parameter_pa / (1.0 - r_ratio)) ** 2
        return si_prefactor() * (oxygen_fraction / self.z_pass) * driving

    def critical_increment_mm_per_cycle(
        self,
        oxygen_fraction: float,
        r_ratio: float,
        c_parameter_mpa: float,
        frequency_hz: float,
    ) -> float:
        """Critical inert crack growth increment da/dN in mm/cycle.

        Hydrogen-accelerated growth is precluded when the actual inert da/dN
        stays BELOW this value; acceleration activates above it.
        """
        if frequency_hz <= 0.0:
            raise ValueError("frequency must be positive")
        rate_m_per_s = self.critical_rate_m_per_s(
            oxygen_fraction, r_ratio, c_parameter_mpa * 1e6
        )
        return rate_m_per_s / frequency_hz * 1000.0

    def critical_frequency_hz(
        self,
        oxygen_fraction: float,
        r_ratio: float,
        c_parameter_mpa: float,
        inert_increment_mm_per_cycle: float,
    ) -> float:
        """Critical load-cycle frequency activating hydrogen-accelerated growth.

        For a fixed inert da/dN, acceleration activates when the frequency
        exceeds this value (oxygen has less time per cycle to passivate).
        """
        if inert_increment_mm_per_cycle <= 0.0:
            raise ValueError("inert increment must be positive")
        rate_m_per_s = self.critical_rate_m_per_s(
            oxygen_fraction, r_ratio, c_parameter_mpa * 1e6
        )
        return rate_m_per_s / (inert_increment_mm_per_cycle / 1000.0)

    @classmethod
    def calibrate_z_pass(
        cls,
        oxygen_fraction: float,
        r_ratio: float,
        c_parameter_mpa: float,
        frequency_hz: float,
        measured_critical_increment_mm_per_cycle: float,
    ) -> float:
        """Solve z_pass from one measured critical increment (paper's procedure).

        The paper calibrated z_pass = 6 on test FCG18 (chi=100 vppm, R=0.1,
        C=150 MPa, f=10 Hz, measured critical da/dN = 1.0e-5 mm/cycle) and then
        predicted all other conditions. This method reproduces that procedure;
        the result is sensitive to the two-significant-figure rounding of the
        published table entries.
        """
        rate_m_per_s = si_prefactor() * oxygen_fraction * (
            (c_parameter_mpa * 1e6) / (1.0 - r_ratio)
        ) ** 2
        measured_rate_m_per_s = (
            measured_critical_increment_mm_per_cycle / 1000.0
        ) * frequency_hz
        return rate_m_per_s / measured_rate_m_per_s


def ctod_channel_height_m(kmax_pa_sqrtm: float) -> float:
    """Crack-channel height h at maximum load, Eq. (A12), in metres.

    h = 0.6 (1 - nu^2) (sigma0/E) (Kmax/sigma0)^2   [elastic-plastic CTOD]
    """
    if kmax_pa_sqrtm <= 0.0:
        raise ValueError("kmax must be positive")
    ratio = kmax_pa_sqrtm / YIELD_STRENGTH_PA
    return (
        CTOD_COEFFICIENT
        * (1.0 - POISSON_RATIO_X52**2)
        * (YIELD_STRENGTH_PA / ELASTIC_MODULUS_PA)
        * ratio**2
    )
