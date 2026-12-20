"""
E2E Tests for Streamlit Dashboard (Global Benchmarking Edition)
"""

from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from src.model import pipeline

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def app_test():
    """Create AppTest fixture."""
    return AppTest.from_file(PROJECT_ROOT / "streamlit_app/app.py", default_timeout=120)


class TestDashboardLoads:
    """Test dashboard loads without errors."""

    def test_dashboard_loads(self, app_test):
        """Test dashboard loads successfully."""
        app_test.run()
        assert len(app_test.title) > 0

    def test_title_present(self, app_test):
        """Test dashboard title is present."""
        app_test.run()
        assert "Global Policy Explorer" in app_test.title[0].value

    def test_start_here_guidance_present(self, app_test):
        """Test the landing page provides a first-run workflow."""
        app_test.run()
        assert any("Start Here" in sub.value for sub in app_test.subheader)

    def test_primary_controls_present(self, app_test):
        """Test the primary control surfaces are rendered."""
        app_test.run()
        labels = [widget.label for widget in app_test.selectbox]
        assert any("Choose a policy" in label for label in labels)
        assert len(app_test.slider) >= 1


class TestSidebarControls:
    """Test all sidebar controls."""

    def test_view_mode_defaults_to_general(self, app_test):
        """Test the app defaults to the general-audience layout."""
        app_test.run()
        view_mode = next(r for r in app_test.radio if "View mode" in r.label)
        assert view_mode.value == "General audience"

    def test_policy_selection(self, app_test):
        """Test policy regime selection."""
        app_test.run()
        # Find by label to be safe
        policy_box = next(s for s in app_test.selectbox if "Choose a policy" in s.label)
        assert policy_box.value == "Current Rules"

        # Change policy
        policy_box.select("Temporary Ban").run()
        assert policy_box.value == "Temporary Ban"


class TestFunctionality:
    """Test dashboard functionality."""

    def test_run_model_button(self, app_test):
        """Test that clicking 'Run Evaluation' generates the expected metric surface."""
        app_test.run()

        run_button = next(b for b in app_test.button if "Run Evaluation" in b.label)
        run_button.click().run()

        metric_labels = [m.label for m in app_test.metric]
        assert "People choosing genetic testing" in metric_labels
        assert "Overall benefit to society" in metric_labels

        uptake_metric = next(
            m for m in app_test.metric if m.label == "People choosing genetic testing"
        )
        welfare_metric = next(m for m in app_test.metric if m.label == "Overall benefit to society")

        assert "%" in uptake_metric.value
        assert "$" in welfare_metric.value

    def test_taper_controls_both_evaluations_and_cache(self, app_test, monkeypatch):
        """Both run paths use the selected taper, including after slider changes."""
        evaluate = pipeline.evaluate_single_policy
        project = pipeline.simulate_evolution
        evaluations = []
        projections = []

        def record_evaluation(params, policy, **kwargs):
            if not kwargs.get("is_annual", False):
                evaluations.append((float(params.baseline_testing_uptake), policy.taper_range))
            return evaluate(params, policy, **kwargs)

        def record_projection(params, policy):
            projections.append(policy.taper_range)
            return project(params, policy)

        monkeypatch.setattr(pipeline, "evaluate_single_policy", record_evaluation)
        monkeypatch.setattr(pipeline, "simulate_evolution", record_projection)
        st.cache_data.clear()
        try:
            app_test.run()
            next(r for r in app_test.radio if "View mode" in r.label).set_value(
                "Research / policy"
            ).run()
            next(s for s in app_test.selectbox if "Select Policy" in s.label).select(
                "Moratorium"
            ).run()
            next(s for s in app_test.slider if "Taper Range" in s.label).set_value(300000).run()
            next(b for b in app_test.button if "Run Evaluation" in b.label).click().run()
            assert not app_test.exception
            assert evaluations == [(0.52, 300000.0)]

            next(b for b in app_test.button if "10-Year Trajectory" in b.label).click().run()
            assert not app_test.exception
            assert projections == [300000.0]

            next(s for s in app_test.slider if "Taper Range" in s.label).set_value(450000).run()
            next(b for b in app_test.button if "Run Evaluation" in b.label).click().run()
            assert not app_test.exception
            assert evaluations[-1] == (0.52, 450000.0)
            assert len(evaluations) == 2

            next(s for s in app_test.slider if "Baseline Testing Share" in s.label).set_value(
                0.63
            ).run()
            next(b for b in app_test.button if "Run Evaluation" in b.label).click().run()
            assert not app_test.exception
            assert evaluations[-1] == (0.63, 450000.0)
            assert len(evaluations) == 3
        finally:
            st.cache_data.clear()
