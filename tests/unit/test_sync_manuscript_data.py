import json
from types import SimpleNamespace
from unittest.mock import Mock, call

from scripts import sync_manuscript_data


def test_main_creates_nested_output_directory_and_writes_manifest(tmp_path, monkeypatch):
    output_file = tmp_path / "fresh-checkout" / "outputs" / "results_manifest.json"
    jurisdictions = ["australia", "new_zealand", "uk", "canada", "us"]
    load_parameters = Mock(side_effect=lambda jurisdiction: jurisdiction)
    evaluate = Mock(
        return_value={
            "ban": SimpleNamespace(
                testing_uptake=0.625,
                welfare_impact=123.456,
                compliance_rate=0.91,
            )
        }
    )
    monkeypatch.setattr(sync_manuscript_data, "OUTPUT_FILE", output_file)
    monkeypatch.setattr(sync_manuscript_data, "load_jurisdiction_parameters", load_parameters)
    monkeypatch.setattr(sync_manuscript_data, "run_full_pipeline", evaluate)
    assert not output_file.parent.exists()

    sync_manuscript_data.main()

    manifest = json.loads(output_file.read_text(encoding="utf-8"))
    expected = {}
    for jurisdiction in jurisdictions:
        expected.update(
            {
                f"{jurisdiction.upper()}_BAN_UPTAKE": "0.6250",
                f"{jurisdiction.upper()}_BAN_WELFARE": "123.46",
                f"{jurisdiction.upper()}_BAN_COMPLIANCE": "0.9100",
            }
        )
    assert manifest == expected
    assert load_parameters.call_args_list == [call(jurisdiction) for jurisdiction in jurisdictions]
    assert evaluate.call_args_list == [call(params=jurisdiction) for jurisdiction in jurisdictions]
