"""Keep artifact files out of Codecov's source-file inventory."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import yaml


def _runner_path(value: str, runner_temp: Path) -> Path:
    prefix = "${{ runner.temp }}"
    assert value.startswith(prefix + "/")
    path = Path(value.replace(prefix, str(runner_temp), 1))
    assert path.is_relative_to(runner_temp)
    return path


def test_coverage_upload_does_not_advertise_artifacts_as_source_files(tmp_path: Path) -> None:
    repository = Path(__file__).resolve().parents[2]
    workflow = yaml.safe_load((repository / ".github/workflows/ci.yaml").read_text())
    steps = workflow["jobs"]["coverage-publication"]["steps"]
    download = next(
        step for step in steps if step.get("uses", "").startswith("actions/download-artifact@")
    )
    upload = next(
        step for step in steps if step.get("uses", "").startswith("codecov/codecov-action@")
    )

    runner_temp = tmp_path / "runner temp with spaces"
    runner_temp.mkdir()
    artifact_directory = _runner_path(download["with"]["path"], runner_temp)
    artifact_directory.mkdir()
    (artifact_directory / "coverage.xml").write_text("<coverage />\n")
    (artifact_directory / "validation.json").write_text('{"fixture": true}\n')

    for step in steps:
        if step.get("name") == "Create empty Codecov upload workspace":
            subprocess.run(
                ["bash", "-e", "-o", "pipefail", "-c", step["run"]],
                cwd=runner_temp,
                env=os.environ | {"RUNNER_TEMP": str(runner_temp)},
                check=True,
            )

    report = _runner_path(upload["with"]["files"], runner_temp)
    assert report.is_file()
    assert report.parent == artifact_directory
    for setting in ("working-directory", "root_dir"):
        root = _runner_path(upload["with"][setting], runner_temp)
        assert root.is_dir()
        advertised_files = sorted(
            path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()
        )
        assert advertised_files == [], (
            "An artifact-only source inventory causes Codecov to discard measured source paths: "
            f"{advertised_files}"
        )
        assert not report.is_relative_to(root)
