"""Layer 3: degradation law — fracture resistance vs lattice hydrogen content.

We use the Mandal saturation form as published in the hydrogen-embrittlement
literature (Mandal et al.; see fit_degradation_law.py provenance):

    K(C) / K(0) = xi + (1 - xi) * exp(-eta * C^b)

with K0 the hydrogen-free toughness, xi the RESIDUAL toughness fraction at
saturation (not the loss fraction), eta the concentration scale, and b a shape
exponent. An earlier draft of this module used a non-standard invented form;
that was corrected after the parameterization audit (see negative-results.md).

The first-round analysis established that these parameters are NOT identifiable
from the current electrochemical-charging data: bootstrap distributions hit
the imposed bounds. This module therefore never returns point-estimate
predictions. Posterior inference is a simple Metropolis MCMC with uniform
priors inside declared bounds; predictions are posterior-predictive bands.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class DegradationLaw:
    """Mandal-form toughness degradation with posterior inference."""

    k0: float  # MPa*sqrt(m), hydrogen-free toughness
    xi_bounds: tuple = (0.0, 1.0)
    eta_bounds: tuple = (0.1, 20.0)
    b_bounds: tuple = (0.2, 5.0)
    label: str = ""

    def predict_curve(self, concentrations: np.ndarray, xi: float, eta: float, b: float) -> np.ndarray:
        """Toughness ratio K(C)/K0 along the curve."""
        return xi + (1.0 - xi) * np.exp(-eta * np.power(concentrations, b))

    def fit_posterior(
        self,
        concentrations: np.ndarray,
        toughness_ratio: np.ndarray,
        ratio_uncertainty: np.ndarray,
        num_samples: int = 20000,
        burn_in: int = 5000,
        seed: int = 42,
    ) -> dict:
        """Metropolis MCMC over (xi, eta, b) with uniform priors in bounds.

        Returns posterior samples and diagnostics. The small-scale MCMC is
        adequate for this 3-parameter problem; convergence must be checked
        via the acceptance rate and visual/trace inspection in practice.
        """
        rng = np.random.default_rng(seed)
        lower = np.array([self.xi_bounds[0], self.eta_bounds[0], self.b_bounds[0]])
        upper = np.array([self.xi_bounds[1], self.eta_bounds[1], self.b_bounds[1]])
        position = 0.5 * (lower + upper)
        scale = (upper - lower) * 0.05

        def log_likelihood(theta: np.ndarray) -> float:
            xi, eta, b = theta
            model = self.predict_curve(concentrations, xi, eta, b)
            residuals = (toughness_ratio - model) / ratio_uncertainty
            return -0.5 * float(np.sum(residuals**2))

        current_ll = log_likelihood(position)
        samples = []
        accepted = 0
        burnin_accepted = 0
        total_steps = burn_in + num_samples
        for step in range(total_steps):
            proposal = position + rng.normal(0.0, scale)
            if np.any(proposal < lower) or np.any(proposal > upper):
                continue
            proposal_ll = log_likelihood(proposal)
            if np.log(rng.uniform()) < proposal_ll - current_ll:
                position, current_ll = proposal, proposal_ll
                accepted += 1
                if step < burn_in:
                    burnin_accepted += 1
            if step < burn_in and (step + 1) % 500 == 0:
                # adapt proposal scale toward ~25% acceptance during burn-in
                rate = burnin_accepted / 500.0
                scale = scale * (1.5 if rate > 0.3 else 0.5 if rate < 0.15 else 1.0)
                scale = np.minimum(scale, (upper - lower) * 0.3)
                scale = np.maximum(scale, (upper - lower) * 1e-4)
                burnin_accepted = 0
            if step >= burn_in:
                samples.append(position.copy())

        samples_array = np.array(samples)
        return {
            "samples": samples_array,
            "acceptance_rate": accepted / total_steps,
            "mean": samples_array.mean(axis=0),
            "credible_90": np.percentile(samples_array, [5, 95], axis=0),
            "parameter_names": ["xi", "eta", "b"],
        }

    def posterior_predictive_band(
        self,
        posterior_samples: np.ndarray,
        concentrations: np.ndarray,
        percentiles: tuple = (5.0, 95.0),
    ) -> dict:
        """Posterior-predictive toughness-ratio band over concentrations."""
        curves = np.array([
            self.predict_curve(concentrations, xi, eta, b)
            for xi, eta, b in posterior_samples
        ])
        return {
            "median": np.median(curves, axis=0),
            "lower": np.percentile(curves, percentiles[0], axis=0),
            "upper": np.percentile(curves, percentiles[1], axis=0),
        }
