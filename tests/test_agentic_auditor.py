from itertools import pairwise

import pytest

from src.model.agentic_auditor import AgenticAuditor
from src.model.dcba_ledger import DCBAResult, compute_dcba


def test_auditor_initialization():
    auditor = AgenticAuditor("configs/stakeholder_personas.yaml")
    assert len(auditor.personas) == 4
    assert "nature" in auditor.personas
    assert "lancet" in auditor.personas


def test_audit_logic():
    auditor = AgenticAuditor("configs/stakeholder_personas.yaml")

    # Create a result where Health Benefits is the dominant positive factor
    result = DCBAResult(
        net_welfare=100.0,
        equity_weighted_welfare=150.0,
        consumer_surplus=10.0,
        producer_surplus=10.0,
        health_benefits=200.0,
        fiscal_impact=-50.0,
        research_externalities=10.0,
        distributional_weight=1.0,
        equity_factor=1.5,
        time_horizon=20,
    )

    verdicts = auditor.audit_policy(result)

    # Lancet should have a high subjective welfare because it weights health_benefits at 0.5
    # Research externalities are losses: 2 + 0.5 + 100 - 5 - 1.5 = 96.0.
    assert verdicts["lancet"].subjective_welfare == pytest.approx(96.0)

    # Treasury weights fiscal_impact at 0.5
    # score = 10*0.1 + 10*0.3 + 200*0.1 - 50*0.5 + 10*0 = 1 + 3 + 20 - 25 + 0 = -1.0
    assert verdicts["treasury"].subjective_welfare == pytest.approx(-1.0)


def test_positive_research_loss_lowers_persona_welfare_and_raises_concern():
    auditor = AgenticAuditor("configs/stakeholder_personas.yaml")
    ledger_inputs = {
        "testing_uptake": 0.0,
        "baseline_uptake": 0.0,
        "insurance_premium": 0.0,
        "baseline_premium": 0.0,
        "insurer_profits": 0.0,
        "baseline_profits": 0.0,
        "setup_cost": 0.0,
    }
    no_loss = compute_dcba(**ledger_inputs, research_value_loss=0.0)
    research_loss = compute_dcba(**ledger_inputs, research_value_loss=100.0)

    # Exercise the actual ledger convention instead of inventing a signed input.
    assert float(research_loss.research_externalities) == pytest.approx(100.0)
    assert float(research_loss.net_welfare - no_loss.net_welfare) == pytest.approx(-100.0)
    before = auditor.audit_policy(no_loss)["nature"]
    after = auditor.audit_policy(research_loss)["nature"]

    assert after.subjective_welfare - before.subjective_welfare == pytest.approx(-50.0)
    assert not before.key_concerns
    assert "Scientific data loss due to privacy restrictions." in after.key_concerns


def test_delphi_consensus():
    auditor = AgenticAuditor("configs/stakeholder_personas.yaml")
    result = DCBAResult(
        net_welfare=1000.0,
        equity_weighted_welfare=1000.0,
        consumer_surplus=500.0,
        producer_surplus=200.0,
        health_benefits=400.0,
        fiscal_impact=-100.0,
        research_externalities=50.0,
        distributional_weight=1.0,
        equity_factor=1.0,
        time_horizon=20,
    )

    history = auditor.run_delphi_session(result, max_rounds=5)

    # Divergence should decrease
    div_start = auditor.compute_divergence(history[0])["coefficient_of_variation"]
    div_end = auditor.compute_divergence(history[-1])["coefficient_of_variation"]

    assert div_end < div_start
    assert len(history) <= 5


def test_delphi_accumulates_adjustments_and_reduces_divergence_every_round(tmp_path):
    auditor = AgenticAuditor(
        config_path=str(tmp_path / "personas.yaml"),
        taught_path=str(tmp_path / "taught.yaml"),
    )
    auditor.add_persona({"id": "low", "weighting": {}}, persist=False)
    auditor.add_persona({"id": "high", "weighting": {"health_benefits": 1.0}}, persist=False)
    result = DCBAResult(
        net_welfare=100.0,
        equity_weighted_welfare=100.0,
        consumer_surplus=0.0,
        producer_surplus=0.0,
        health_benefits=100.0,
        fiscal_impact=0.0,
        research_externalities=0.0,
        distributional_weight=1.0,
        equity_factor=1.0,
    )

    history = auditor.run_delphi_session(result, max_rounds=5)

    assert len(history) == 5
    expected_scores = [(0.0, 100.0), (5.0, 95.0), (9.5, 90.5), (13.55, 86.45), (17.195, 82.805)]
    for verdicts, (low, high) in zip(history, expected_scores, strict=True):
        assert verdicts["low"].subjective_welfare == pytest.approx(low)
        assert verdicts["high"].subjective_welfare == pytest.approx(high)

    divergence = [auditor.compute_divergence(verdicts) for verdicts in history]
    for previous, current in pairwise(divergence):
        assert current["range"] < previous["range"]
        assert current["std_dev"] < previous["std_dev"]
        assert current["coefficient_of_variation"] < previous["coefficient_of_variation"]
        assert current["mean_subjective_welfare"] == pytest.approx(50.0)
