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

    def test_calibration_brackets_point_implied_strengths(self):
        model = UptakeModel.calibrated_to_l360()
        implied = model.point_implied_strengths
        assert len(implied) == 2
        assert min(implied.values()) < model.inhibition_strength.value < max(implied.values())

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
        weak = critical_flaw_depth_mm(40.0, 300.0, geometry_factor=1.0)
        tough = critical_flaw_depth_mm(80.0, 300.0, geometry_factor=1.0)
        assert tough == pytest.approx(weak * 4.0)  # quadratic scaling

    def test_detection_requirement_consistency(self):
        from material_state.assessment import detection_requirement
        rng = np.random.default_rng(3)
        samples = rng.normal(60.0, 10.0, 2000)
        result = detection_requirement(samples, stress_mpa=300.0, wall_thickness_mm=10.0,
                                       reliability=0.95, geometry_factor=1.0)
        assert result["required_detection_mm"] < result["critical_flaw_median_mm"]
        assert 0.0 < result["required_detection_fraction_of_wall"] < 2.0



class TestPassivationModel:
    """Unit tests for the Somerday 2013 passivation model.

    Table A1 acceptance values are tested in
    artifacts/analysis/acceptance/passivation_table_a1.py; here we test
    mechanics and scaling laws only.
    """
    from material_state.passivation import PassivationModel

    def test_linear_scaling_in_oxygen(self):
        from material_state.passivation import PassivationModel
        model = PassivationModel(z_pass=6.0)
        low = model.critical_increment_mm_per_cycle(1e-5, 0.1, 150.0, 10.0)
        high = model.critical_increment_mm_per_cycle(1e-4, 0.1, 150.0, 10.0)
        assert abs(high / low - 10.0) < 1e-9

    def test_r_ratio_scaling(self):
        from material_state.passivation import PassivationModel
        model = PassivationModel(z_pass=6.0)
        low_r = model.critical_increment_mm_per_cycle(1e-3, 0.1, 150.0, 10.0)
        high_r = model.critical_increment_mm_per_cycle(1e-3, 0.5, 150.0, 10.0)
        assert abs(high_r / low_r - (0.9 / 0.5) ** 2) < 1e-9

    def test_inverse_frequency(self):
        from material_state.passivation import PassivationModel
        model = PassivationModel(z_pass=6.0)
        increment = model.critical_increment_mm_per_cycle(1e-4, 0.1, 150.0, 10.0)
        frequency = model.critical_frequency_hz(1e-4, 0.1, 150.0, increment)
        assert abs(frequency - 10.0) < 1e-6

    def test_calibration_requires_positive_inputs(self):
        from material_state.passivation import PassivationModel
        model = PassivationModel(z_pass=6.0)
        with pytest.raises(ValueError):
            model.critical_increment_mm_per_cycle(1e-4, 1.0, 150.0, 10.0)
        with pytest.raises(ValueError):
            model.critical_increment_mm_per_cycle(1e-4, 0.1, 150.0, 0.0)
