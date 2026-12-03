"""Configuration and numeric provenance for the sensor-to-decision integration demo.

The physical inputs are the Sandia transmission-pipe reference case already
acceptance-tested in ``artifacts/analysis/acceptance/sandia_benchmark_acceptance.py``.
Every operational or inverse-model quantity that is not measured is explicitly
labeled ASSUMED here and is varied in the sensitivity analysis.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Dict, Tuple

BAR_TO_MPA = 0.1  # DERIVED: exact SI conversion, 1 bar = 0.1 MPa.
SECONDS_PER_DAY = 86400.0  # STANDARD: exact SI definition of one day.
DAYS_PER_JULIAN_YEAR = 365.25  # STANDARD: Julian-year reporting conversion.


@dataclass(frozen=True)
class EngineeringCase:
    """Validated Sandia reference pipe, defect, material, and pressure cycle."""

    outer_diameter_m: float
    wall_thickness_m: float
    yield_strength_mpa: float
    fracture_resistance_mpa_sqrtm: float
    max_pressure_mpa: float
    r_ratio: float
    temperature_k: float
    hydrogen_volume_fraction: float
    nominal_initial_depth_fraction: float
    initial_flaw_length_m: float
    critical_depth_fraction: float
    pressure_cycle_frequency_hz: float
    ili_depth_tolerance_fraction_of_wall: float

    @property
    def min_pressure_mpa(self) -> float:
        """Minimum pressure derived from the R ratio definition."""
        return self.r_ratio * self.max_pressure_mpa

    @property
    def cycles_per_day(self) -> float:
        """Pressure-cycle frequency converted to cycles per day."""
        return self.pressure_cycle_frequency_hz * SECONDS_PER_DAY

    @property
    def initial_depth_lower_fraction(self) -> float:
        """Lower end of the declared initial sizing-uncertainty band."""
        return self.nominal_initial_depth_fraction - self.ili_depth_tolerance_fraction_of_wall

    @property
    def initial_depth_upper_fraction(self) -> float:
        """Upper end of the declared initial sizing-uncertainty band."""
        return self.nominal_initial_depth_fraction + self.ili_depth_tolerance_fraction_of_wall


@dataclass(frozen=True)
class MagneticGeometry:
    """Geometry of the passive magnetic monitoring channel."""

    sensor_standoff_m: float
    surface_reference_standoff_m: float
    falloff_exponent: float
    reference_depth_fraction: float


@dataclass(frozen=True)
class MagneticTransfer:
    """Phenomenological crack-depth-to-magnetic-anomaly transfer parameters.

    ``surface_amplitude_tesla`` is the surface-class anomaly amplitude at the
    reference end-of-assessment crack depth before standoff falloff.  The shape
    exponent is not measured for this pipeline geometry; it is an explicit
    inverse-model assumption and is varied in sensitivity cases.
    """

    surface_amplitude_tesla: float
    shape_exponent: float


@dataclass(frozen=True)
class PopulationSpec:
    """Discretized initial-defect population used for inversion and scoring."""

    lower_depth_fraction: float
    upper_depth_fraction: float
    spacing_fraction_of_wall: float

    def depth_grid(self) -> Tuple[float, ...]:
        """Return the uniformly spaced population grid as immutable values."""
        count = int(round((self.upper_depth_fraction - self.lower_depth_fraction)
                          / self.spacing_fraction_of_wall)) + 1
        return tuple(self.lower_depth_fraction + index * self.spacing_fraction_of_wall
                     for index in range(count))


@dataclass(frozen=True)
class MeasurementSpec:
    """Noise and snapshot protocol of the quantum magnetometry channel."""

    noise_density_tesla_per_sqrt_hz: float
    integration_time_s: float
    monte_carlo_trials: int


@dataclass(frozen=True)
class DecisionPolicy:
    """Operator decision rules used in the demonstration."""

    intervention_lead_time_days: float
    statistical_alpha: float
    false_alarm_validation_trials: int


@dataclass(frozen=True)
class IntegrationConfiguration:
    """Complete configuration for one integration-demo evaluation."""

    engineering: EngineeringCase
    magnetic_geometry: MagneticGeometry
    truth_transfer: MagneticTransfer
    inversion_transfer: MagneticTransfer
    population: PopulationSpec
    measurement: MeasurementSpec
    decision: DecisionPolicy
    random_seed: int

    def with_updates(self, **overrides) -> "IntegrationConfiguration":
        """Return a copy with top-level dataclass sections replaced."""
        return replace(self, **overrides)


def reference_configuration() -> IntegrationConfiguration:
    """Construct the documented nominal configuration.

    Provenance classes follow NUMERIC-PROVENANCE.md.  The inline sources below
    are the provenance strings required by that policy.
    """

    engineering = EngineeringCase(
        outer_diameter_m=0.324,  # STANDARD: Sandia H2IQ slides; acceptance script line input.
        wall_thickness_m=0.0127,  # STANDARD: Sandia H2IQ slides; acceptance script line input.
        yield_strength_mpa=359.0,  # STANDARD: API 5L X52 SMYS, used in the Sandia acceptance test.
        fracture_resistance_mpa_sqrtm=55.0,  # STANDARD in Sandia example: K_material > 55 MPa sqrt(m).
        max_pressure_mpa=200.0 * BAR_TO_MPA,  # STANDARD: Sandia reference case, 200 bar.
        r_ratio=0.5,  # STANDARD: Sandia reference case, R = 0.5.
        temperature_k=293.0,  # ASSUMED: ambient temperature, explicitly flagged in the acceptance test.
        hydrogen_volume_fraction=1.0,  # STANDARD: Sandia 100% gaseous hydrogen case.
        nominal_initial_depth_fraction=0.25,  # STANDARD: Sandia reference flaw a/t = 0.25.
        initial_flaw_length_m=0.040,  # STANDARD: Sandia reference flaw surface length 2c = 40 mm.
        critical_depth_fraction=0.80,  # STANDARD endpoint of the validated HELPR life assessments.
        pressure_cycle_frequency_hz=2.3e-5,  # STANDARD-grounded: NIST 2-3 cycles/day; Stage E uses 2.3e-5 Hz.
        ili_depth_tolerance_fraction_of_wall=0.10,  # ASSUMED: +/-10% wall ILI tolerance in Stage E, pending API 1163.
    )

    magnetic_geometry = MagneticGeometry(
        sensor_standoff_m=0.010,  # ASSUMED nominal coated/insulated standoff; Stage G identifies 5-10 mm as quantum-only.
        surface_reference_standoff_m=0.002,  # Stage G anchored-falloff reference standoff, 2 mm.
        falloff_exponent=3.0,  # Stage G parametric cubic falloff model; not finite element.
        reference_depth_fraction=engineering.critical_depth_fraction,  # DERIVED: anomaly normalized at a/t = 0.8.
    )

    surface_low_tesla = 1.0e-6  # Stage G passive-SMFL band low end: 1 microT at the surface class.
    surface_high_tesla = 25.0e-6  # MEASURED anchor cited in Stage G: at most about 25 microT, doi 10.3233/JAE-180031.
    nominal_surface_tesla = (surface_low_tesla * surface_high_tesla) ** 0.5  # DERIVED: geometric midpoint of the documented band.

    truth_transfer = MagneticTransfer(
        surface_amplitude_tesla=nominal_surface_tesla,
        shape_exponent=1.0,  # ASSUMED calibrated linear trending law; sensitivity scans 0.5 and 2.0.
    )
    inversion_transfer = truth_transfer  # Nominal case assumes a calibrated transfer function.

    population = PopulationSpec(
        lower_depth_fraction=engineering.initial_depth_lower_fraction,  # DERIVED: nominal 0.25 - 0.10.
        upper_depth_fraction=engineering.initial_depth_upper_fraction,  # DERIVED: nominal 0.25 + 0.10.
        spacing_fraction_of_wall=0.005,  # NUMERICAL: five times finer than the Stage G 0.025 wall requirement.
    )

    measurement = MeasurementSpec(
        noise_density_tesla_per_sqrt_hz=164.0e-12,  # SIMULATED artifact: Ramsey floor 164 pT/sqrt(Hz), nv_ramsey_result.json.
        integration_time_s=1.0,  # ASSUMED conservative snapshot integration; sensitivity scans 60 s and 3600 s.
        monte_carlo_trials=4096,  # NUMERICAL: same trial count as the documented Ramsey shot count; convergence checked by standard error.
    )

    decision = DecisionPolicy(
        intervention_lead_time_days=90.0,  # ASSUMED inspection/repair mobilization time; sensitivity scans 30 and 180 days.
        statistical_alpha=0.05,  # ASSUMED campaign-level false-alarm and conservative-tail probability; sensitivity scans 0.01 and 0.10.
        false_alarm_validation_trials=4096,  # NUMERICAL: matched to the measurement Monte Carlo resolution.
    )

    return IntegrationConfiguration(
        engineering=engineering,
        magnetic_geometry=magnetic_geometry,
        truth_transfer=truth_transfer,
        inversion_transfer=inversion_transfer,
        population=population,
        measurement=measurement,
        decision=decision,
        random_seed=20261203,  # NUMERICAL: reproducibility seed derived from the execution date, not a physical input.
    )


def provenance_notes() -> Dict[str, str]:
    """Return machine-readable provenance statements for the report and JSON."""
    return {
        "pipe_geometry": "STANDARD: Sandia H2IQ reference, OD 324 mm and wall 12.7 mm; reproduced in artifacts/analysis/acceptance/sandia_benchmark_acceptance.py.",
        "steel": "STANDARD: API 5L X52 SMYS 359 MPa; Sandia fracture-resistance input K_material > 55 MPa sqrt(m).",
        "pressure_cycle": "STANDARD: Sandia 200 bar, R=0.5, 100% H2 reference; 293 K remains ASSUMED as in the acceptance test.",
        "initial_flaw": "STANDARD: Sandia a/t=0.25 and 2c=40 mm; population endpoints derive from the ASSUMED +/-10% wall ILI tolerance documented in Stage E.",
        "critical_depth": "STANDARD endpoint a/t=0.8 used by the HELPR acceptance tests; it is an end-of-assessment threshold, not a newly measured fracture toughness result.",
        "cycling_cadence": "STANDARD-grounded: NIST documents 2-3 pressurization cycles/day; the project uses 2.3e-5 Hz (about 1.987 cycles/day).",
        "magnetic_amplitude": "MEASURED/ASSUMED band: Stage G passive-SMFL surface band 1-25 microT; 25 microT is the literature anchor doi 10.3233/JAE-180031, while the geometric midpoint 5 microT is a declared nominal assumption.",
        "magnetic_transfer_shape": "ASSUMED: power-law exponent 1.0 for calibrated trending; no pipeline-specific crack-depth transfer curve is documented, so exponents 0.5, 1.0, and 2.0 are scanned.",
        "standoff_falloff": "ASSUMED parametric model: Stage G cubic falloff anchored at 2 mm; nominal 10 mm standoff, with 2/10/20 mm sensitivity.",
        "sensor_noise": "SIMULATED: idealized single-center Ramsey floor 164 pT/sqrt(Hz) in artifacts/stageG/nv_ramsey_result.json; degraded nT-class effective noise is scanned because field repeatability is unresolved.",
        "decision_lead_time": "ASSUMED: 90-day nominal inspection/repair mobilization time, scanned at 30/90/180 days because operator logistics are not documented in the repository.",
        "statistical_alpha": "ASSUMED: 0.05 campaign-level statistical budget, scanned at 0.01/0.05/0.10.",
    }
