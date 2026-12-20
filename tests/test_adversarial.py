import jax.numpy as jnp
import pytest

from src.model.adversarial_engine import (
    AdversarialEngine,
    evaluate_welfare_pure,
    parameter_mapping,
)
from src.model.module_a_behavior import compute_perceived_penalty_wrapper, get_standard_policies
from src.model.parameters import get_default_parameters, load_jurisdiction_parameters


@pytest.mark.parametrize("raw_elasticity", [-4.0, 0.0, 4.0])
def test_parameter_mapping_preserves_discrimination_pressure(raw_elasticity):
    params, _ = parameter_mapping(
        {
            "adverse_selection_elasticity": raw_elasticity,
            "demand_elasticity_high_risk": raw_elasticity,
        },
        get_default_parameters(),
    )
    policies = get_standard_policies()

    assert float(params.adverse_selection_elasticity) > 0.0
    assert float(params.demand_elasticity_high_risk) < 0.0
    status_quo_penalty = compute_perceived_penalty_wrapper(params, policies["status_quo"])
    protected_penalty = compute_perceived_penalty_wrapper(params, policies["ban"])
    assert 0.0 <= protected_penalty < status_quo_penalty


@pytest.mark.parametrize("jurisdiction", ["australia", "new_zealand", "uk", "canada", "us"])
def test_parameter_mapping_can_represent_configured_elasticities(jurisdiction):
    params = load_jurisdiction_parameters(jurisdiction)
    mapped, _ = parameter_mapping(
        {
            "adverse_selection_elasticity": jnp.log(jnp.expm1(params.adverse_selection_elasticity)),
            "demand_elasticity_high_risk": jnp.log(jnp.expm1(-params.demand_elasticity_high_risk)),
        },
        params,
    )

    assert float(mapped.adverse_selection_elasticity) == pytest.approx(
        params.adverse_selection_elasticity
    )
    assert float(mapped.demand_elasticity_high_risk) == pytest.approx(
        params.demand_elasticity_high_risk
    )


@pytest.mark.parametrize("steps", [1, 5])
@pytest.mark.parametrize("policy_id", ["moratorium", "ban"])
def test_reported_minimum_matches_returned_scenario(steps, policy_id):
    params = get_default_parameters()
    policies = get_standard_policies()
    engine = AdversarialEngine(learning_rate=0.2, steps=steps, n_individuals=50)

    result = engine.find_worst_case(policies[policy_id], policies["status_quo"], params)
    risk_params = {
        "risk_high": result.worst_case_theta["final_risk_high"],
        "risk_low": result.worst_case_theta["final_risk_low"],
        "proportion_high": result.worst_case_theta["final_proportion_high"],
    }
    reform = evaluate_welfare_pure(
        result.worst_case_params, policies[policy_id], risk_params, n_individuals=50
    )
    baseline = evaluate_welfare_pure(
        result.worst_case_params, policies["status_quo"], risk_params, n_individuals=50
    )

    assert result.success
    assert len(result.loss_history) == steps
    assert result.min_welfare_delta == min(result.loss_history)
    assert result.min_welfare_delta == pytest.approx(
        float(reform.net_welfare - baseline.net_welfare), rel=1e-5, abs=1e-3
    )
    assert result.min_welfare_delta == pytest.approx(
        float(
            result.reform_welfare_result.net_welfare - result.baseline_welfare_result.net_welfare
        ),
        rel=1e-5,
        abs=1e-3,
    )
    if steps == 1:
        # A single evaluated loss belongs to the initial, pre-update parameters.
        expected_theta = {
            "proportion_high": 0.0,
            "risk_low": -1.0,
            "risk_high_delta": 0.0,
            "demand_elasticity_high_risk": 0.0,
            "adverse_selection_elasticity": 0.0,
            "baseline_loading": 0.0,
            "moratorium_effect": 0.0,
        }
        assert {name: result.worst_case_theta[name] for name in expected_theta} == expected_theta


def test_adversarial_engine_optimization():
    """Verify that the adversarial engine can find a worst-case scenario."""
    params = get_default_parameters()
    policies = get_standard_policies()

    status_quo = policies["status_quo"]
    ban = policies["ban"]

    # Use small number of steps for fast test
    engine = AdversarialEngine(learning_rate=0.05, steps=20, n_individuals=100)
    result = engine.find_worst_case(ban, status_quo, params)

    assert result.success
    assert result.min_welfare_delta is not None
    assert len(result.loss_history) == 20
    assert "final_proportion_high" in result.worst_case_theta


def test_policy_comparison():
    """Verify the multi-policy comparison method."""
    params = get_default_parameters()
    policies = get_standard_policies()

    engine = AdversarialEngine(learning_rate=0.05, steps=5, n_individuals=50)
    # Only test a subset for speed
    test_policies = [policies["moratorium"], policies["ban"]]

    results = engine.run_policy_comparison(test_policies, policies["status_quo"], params)

    assert len(results) == 2
    assert "moratorium" in results
    assert "ban" in results
