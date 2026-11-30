"""Unit tests for the material_state package."""
import numpy as np
import pytest

from material_state import (
    ChargingRegime,
    DegradationLaw,
    ModelParameter,
    TrappingModel,
    UptakeModel,
)


def make_parameter(name, value, units, regime=ChargingRegime.GASEOUS):
    return ModelParameter(
        name=name, value=value, uncertainty=value * 0.1,
        units=units, provenance="test fixture", regime=regime,
        bounds=(0.0, value * 10),
    )


class TestModelParameter:
    def test_requires_units(self):
        with pytest.raises(ValueError):
            ModelParameter(name="bad", value=1.0, uncertainty=0.1,
                           units="", provenance="test")

    def test_regime_enforcement(self):
        electro = make_parameter("sol", 17.0, "wppm/bar^0.5", ChargingRegime.ELECTROCHEMICAL)
        with pytest.raises(ValueError):
            electro.check_regime(ChargingRegime.GASEOUS)
        electro.check_regime(ChargingRegime.ELECTROCHEMICAL)  # must not raise


class TestUptakeModel:
    def test_pure_hydrogen_is_baseline(self):
        model = UptakeModel.calibrated_to_l360()
        assert model.reduction_factor(0.0) == pytest.approx(1.0)

    def test_oxygen_inhibits_monotonically(self):
        model = UptakeModel.calibrated_to_l360()
        assert model.reduction_factor(35.0) < 1.0
        assert model.reduction_factor(350.0) < model.reduction_factor(35.0)

    def test_calibration_in_range_of_measurements(self):
        model = UptakeModel.calibrated_to_l360()
        # measured: 35 ppm -> 0.449, 350 ppm -> 0.0325; calibrated model
        # must produce values of the right order at both points
        assert 0.05 < model.reduction_factor(35.0) < 0.9
        assert 0.005 < model.reduction_factor(350.0) < 0.4

    def test_sieverts_scaling(self):
        model = UptakeModel.calibrated_to_l360()
        assert model.sieverts_surface_concentration(2.0, 100.0) == pytest.approx(20.0)


class TestTrappingModel:
    def test_traps_reduce_diffusivity(self):
        model = TrappingModel.x70_baseline()
        assert model.effective_diffusivity(298.0) < model.lattice_diffusivity.value

    def test_trapped_fraction_in_unit_interval(self):
        model = TrappingModel.x70_baseline()
        fraction = model.trapped_fraction(1.0, 298.0)
        assert 0.0 <= fraction <= 1.0

    def test_hotter_releases_traps(self):
        model = TrappingModel.x70_baseline()
        assert (model.effective_diffusivity(400.0)
                > model.effective_diffusivity(250.0))


class TestDegradationLaw:
    def test_curve_endpoints(self):
        law = DegradationLaw(k0=75.0)
        conc = np.array([0.0, 100.0])
        curve = law.predict_curve(conc, xi=0.8, eta=3.0, b=1.5)
        assert curve[0] == pytest.approx(1.0)
        assert curve[1] == pytest.approx(0.8)  # xi is the residual saturation fraction

    def test_posterior_recovers_synthetic_truth(self):
        law = DegradationLaw(k0=75.0)
        true_xi, true_eta, true_b = 0.6, 5.0, 1.5
        rng = np.random.default_rng(0)
        conc = np.linspace(0.0, 2.0, 12)
        truth = law.predict_curve(conc, true_xi, true_eta, true_b)
        noisy = truth + rng.normal(0.0, 0.01, size=conc.shape)
        posterior = law.fit_posterior(
            conc, noisy, np.full_like(conc, 0.01),
            num_samples=6000, burn_in=2000, seed=1,
        )
        assert 0.05 < posterior["acceptance_rate"] < 0.9
        xi_samples = posterior["samples"][:, 0]
        # posterior credible interval on xi should bracket the synthetic truth
        xi_lo, xi_hi = np.percentile(xi_samples, [5, 95])
        assert xi_lo < true_xi < xi_hi

    def test_posterior_band_ordering(self):
        law = DegradationLaw(k0=75.0)
        conc = np.linspace(0.0, 2.0, 20)
        rng = np.random.default_rng(2)
        samples = np.column_stack([
            rng.uniform(0.5, 0.9, 200),
            rng.uniform(2.0, 8.0, 200),
            rng.uniform(1.0, 2.0, 200),
        ])
        band = law.posterior_predictive_band(samples, conc)
        assert np.all(band["lower"] <= band["median"])
        assert np.all(band["median"] <= band["upper"])


class TestAssessment:
    def test_hoop_stress_scaling(self):
        from material_state.assessment import hoop_stress_mpa
        stress = hoop_stress_mpa(pressure_bar=100.0, outer_diameter_mm=660.0, wall_thickness_mm=10.0)
        # 10 MPa * 650 / 20 = 325 MPa
        assert stress == pytest.approx(325.0)
        # linear in pressure
        assert hoop_stress_mpa(50.0, 660.0, 10.0) == pytest.approx(stress / 2)

    def test_thin_wall_guard(self):
        from material_state.assessment import hoop_stress_mpa
        with pytest.raises(ValueError):
            hoop_stress_mpa(100.0, 100.0, 20.0)  # D/t = 5

    def test_tougher_means_larger_critical_flaw(self):
        from material_state.assessment import critical_flaw_depth_mm
        weak = critical_flaw_depth_mm(40.0, 300.0)
        tough = critical_flaw_depth_mm(80.0, 300.0)
        assert tough == pytest.approx(weak * 4.0)  # quadratic scaling

    def test_detection_requirement_consistency(self):
        from material_state.assessment import detection_requirement
        rng = np.random.default_rng(3)
        samples = rng.normal(60.0, 10.0, 2000)
        result = detection_requirement(samples, stress_mpa=300.0, wall_thickness_mm=10.0)
        assert result["required_detection_mm"] < result["critical_flaw_median_mm"]
        assert 0.0 < result["required_detection_fraction_of_wall"] < 2.0


class TestFatigue:
    def test_hydrogen_growth_faster_than_air(self):
        from material_state.fatigue import make_hydrogen_growth_model
        model = make_hydrogen_growth_model(volume_fraction_h2=1.0)
        # at moderate delta-K, hydrogen rate exceeds the air Paris curve
        dn_hydrogen = model.calc_delta_n(1e-4, 20.0, 0.5)
        import math
        dn_air = 1e-4 / (6.89e-12 * 20.0 ** 3)
        assert dn_hydrogen < dn_air  # fewer cycles per increment = faster growth

    def test_cycles_decrease_for_weaker_endpoint(self):
        from material_state.fatigue import cycles_to_failure, make_hydrogen_growth_model
        model = make_hydrogen_growth_model(volume_fraction_h2=1.0)
        far = cycles_to_failure(model, 1e-3, 8e-3, 100.0)
        near = cycles_to_failure(model, 1e-3, 4e-3, 100.0)
        assert 0 < near < far

    def test_immediate_failures_counted(self):
        from material_state.fatigue import fatigue_life_distribution, make_hydrogen_growth_model
        model = make_hydrogen_growth_model(volume_fraction_h2=1.0)
        # very low toughness at high stress: critical flaw below initial depth
        result = fatigue_life_distribution(
            np.array([5.0, 5.0, 200.0]), model,
            initial_depth_m=3e-3, mean_stress_mpa=300.0, stress_ratio_r=0.5,
            wall_thickness_m=12.7e-3, max_cycles=1e6,
        )
        assert result["immediate_failure_fraction"] > 0.5
