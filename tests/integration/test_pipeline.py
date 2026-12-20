import pytest

from src.model.parameters import PolicyConfig, get_default_parameters
from src.model.pipeline import (
    compare_policies,
    evaluate_policy_sweep,
    evaluate_single_policy,
    generate_policy_summary,
)


class TestEvaluateSinglePolicy:
    def test_basic_evaluation(self):
        """Test that single policy evaluation runs."""
        params = get_default_parameters()
        policy = PolicyConfig(
            name="test",
            description="test",
            allow_genetic_test_results=True,
        )
        result = evaluate_single_policy(params, policy)
        assert result.policy_name == "test"
        assert result.testing_uptake is not None

    def test_premiums_positive(self):
        """Test that premiums are non-negative."""
        params = get_default_parameters()
        policy = PolicyConfig(
            name="test",
            description="test",
            allow_genetic_test_results=True,
        )
        result = evaluate_single_policy(params, policy)
        assert float(result.insurance_premiums["premium_high"]) >= 0
        assert float(result.insurance_premiums["premium_low"]) >= 0

    def test_evaluation_includes_real_ledger_and_proxy_metrics(self):
        """Test that evaluation exposes derived welfare and proxy outputs."""
        params = get_default_parameters()
        policy = PolicyConfig(
            name="test_ban",
            description="Test ban",
            allow_genetic_test_results=False,
            allow_family_history=False,
            enforcement_strength=1.0,
            penalty_max=1000000.0,
        )

        result = evaluate_single_policy(params, policy)

        assert "proxy" in result.all_metrics
        assert "residual_information_gap" in result.all_metrics["proxy"]
        assert "welfare" in result.all_metrics
        # Use net_welfare as exported by the pipeline
        assert "net_welfare" in result.all_metrics["welfare"]


class TestComparePolicies:
    @pytest.fixture
    def comparison_inputs(self):
        params = get_default_parameters()
        return params, evaluate_policy_sweep(params)

    def test_comparison_structure(self):
        """Test that comparison output has correct structure."""
        params = get_default_parameters()
        results = evaluate_policy_sweep(params)

        # Updated to expect dict from evaluate_policy_sweep results
        comparisons = compare_policies(results, baseline_name="status_quo")

        assert "moratorium" in comparisons
        assert "uptake_delta" in comparisons["moratorium"]
        assert "welfare_delta" in comparisons["moratorium"]

    def test_comparison_computes_changes(self):
        """Test that comparison correctly computes deltas."""
        params = get_default_parameters()
        results = evaluate_policy_sweep(params)

        comparisons = compare_policies(results, baseline_name="status_quo")

        # Welfare delta should be non-zero for ban vs sq
        assert abs(comparisons["ban"]["welfare_delta"]) > 0

    def test_parameter_mode_uses_requested_baseline_and_reform(self, comparison_inputs):
        params, results = comparison_inputs

        comparison = compare_policies(params, baseline_name="moratorium", reform_name="ban")
        baseline = results["moratorium"]
        reform = results["ban"]

        assert comparison == pytest.approx(
            {
                "uptake_delta": float(reform.testing_uptake - baseline.testing_uptake),
                "welfare_delta": float(reform.welfare_impact - baseline.welfare_impact),
                "compliance_delta": float(reform.compliance_rate - baseline.compliance_rate),
                "welfare_change": float(reform.welfare_impact - baseline.welfare_impact),
            }
        )
        assert comparison["welfare_delta"] != 0.0

    def test_parameter_mode_without_reform_matches_result_mode(self, comparison_inputs):
        params, results = comparison_inputs

        parameter_comparisons = compare_policies(params, baseline_name="ban")
        result_comparisons = compare_policies(results, baseline_name="ban")

        assert set(parameter_comparisons) == {"status_quo", "moratorium"}
        for name, comparison in parameter_comparisons.items():
            assert comparison == pytest.approx(result_comparisons[name])

    def test_result_mode_accepts_subset_without_status_quo(self, comparison_inputs):
        _, results = comparison_inputs
        subset = {name: results[name] for name in ("moratorium", "ban")}

        comparison = compare_policies(subset, baseline_name="moratorium", reform_name="ban")
        reverse = compare_policies(subset, baseline_name="ban", reform_name="moratorium")

        assert comparison["welfare_delta"] != 0.0
        for metric, delta in comparison.items():
            assert reverse[metric] == pytest.approx(-delta)

    @pytest.mark.parametrize("input_mode", ["parameters", "results"])
    @pytest.mark.parametrize("missing_name", ["baseline_name", "reform_name"])
    def test_unknown_policy_is_rejected(self, comparison_inputs, input_mode, missing_name):
        params, results = comparison_inputs
        options = {"baseline_name": "status_quo", "reform_name": "ban"}
        options[missing_name] = "missing_policy"

        with pytest.raises(KeyError, match="missing_policy"):
            compare_policies(params if input_mode == "parameters" else results, **options)

    @pytest.mark.parametrize("input_mode", ["parameters", "results"])
    def test_same_policy_has_zero_deltas(self, comparison_inputs, input_mode):
        params, results = comparison_inputs

        comparison = compare_policies(
            params if input_mode == "parameters" else results,
            baseline_name="moratorium",
            reform_name="moratorium",
        )

        assert comparison == dict.fromkeys(
            ["uptake_delta", "welfare_delta", "compliance_delta", "welfare_change"], 0.0
        )


class TestGeneratePolicySummary:
    def test_summary_contains_metrics(self):
        """Test that summary string includes key metrics."""
        params = get_default_parameters()
        results = evaluate_policy_sweep(params)

        summary = generate_policy_summary(results)

        assert "POLICY IMPACT SUMMARY" in summary
        assert "Testing Uptake" in summary


class TestRunFullEvaluation:
    def test_full_evaluation_with_custom_params(self):
        """Test evaluation with parameter overrides."""
        base_params = get_default_parameters()
        params = base_params.model_copy(update={"deterrence_elasticity": 0.5})
        results = evaluate_policy_sweep(params)
        assert len(results) >= 3
        assert "status_quo" in results
