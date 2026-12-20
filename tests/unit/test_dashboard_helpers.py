"""
Unit tests for dashboard helper functions.
"""

import pytest

from src.model.module_a_behavior import get_standard_policies
from streamlit_app.dashboard_helpers import build_evaluation_policy, evaluate_sandbox_policy


def test_evaluation_policy_applies_custom_taper_without_changing_standard():
    standard = get_standard_policies()["moratorium"]

    policy = build_evaluation_policy("moratorium", 350000.0)

    assert policy.taper_range == 350000.0
    assert policy.sum_insured_caps == standard.sum_insured_caps
    assert get_standard_policies()["moratorium"].taper_range == standard.taper_range


@pytest.mark.parametrize("policy_id", ["status_quo", "ban"])
def test_taper_control_only_changes_moratorium(policy_id):
    policy = build_evaluation_policy(policy_id, 350000.0)

    assert policy.taper_range == get_standard_policies()[policy_id].taper_range


def test_evaluate_sandbox_policy_runs_through_core_pipeline():
    """Test that sandbox evaluation returns expected result structure."""
    # Signature: baseline_testing_uptake, deterrence_elasticity, enforcement_effectiveness, penalty_rate
    result = evaluate_sandbox_policy(
        baseline_testing_uptake=0.52,
        deterrence_elasticity=0.18,
        enforcement_effectiveness=0.5,
        penalty_rate=0.05,
    )

    # Result is a PolicyEvaluationResult dataclass
    assert result.testing_uptake is not None
    assert result.welfare_impact is not None
    assert result.compliance_rate is not None
    assert result.policy_name == "sandbox_policy"
