"""Logging configuration must be safe in a clean checkout and in library imports."""

import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def run_logging_script(script: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    """Isolate Loguru's process-global sinks from the rest of the test suite."""
    env = os.environ.copy()
    inherited_path = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        os.pathsep.join((str(PROJECT_ROOT), inherited_path))
        if inherited_path
        else str(PROJECT_ROOT)
    )
    return subprocess.run(
        [sys.executable, "-c", script],
        cwd=cwd,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )


def test_import_preserves_logging_sinks_and_does_not_create_files(tmp_path: Path) -> None:
    run_logging_script(
        "from loguru import logger\n"
        "messages = []\n"
        "logger.add(messages.append, format='{message}')\n"
        "from src.utils import logging_config, path_resolver\n"
        "logger.info('existing sink survives import')\n"
        "assert any('existing sink survives import' in str(m) for m in messages)\n",
        tmp_path,
    )
    assert list(tmp_path.iterdir()) == []


def test_setup_defaults_to_console_without_creating_files(tmp_path: Path) -> None:
    result = run_logging_script(
        "from src.utils.logging_config import setup_logging\n"
        "setup_logging().info('console only')\n",
        tmp_path,
    )
    assert "console only" in result.stderr
    assert list(tmp_path.iterdir()) == []


def test_explicit_file_sink_creates_missing_parent_directories(tmp_path: Path) -> None:
    run_logging_script(
        "from pathlib import Path\n"
        "from src.utils.logging_config import setup_logging\n"
        "logger = setup_logging(log_file=Path('nested/logs/run.log'))\n"
        "logger.info('explicit file sink')\n"
        "logger.remove()\n",
        tmp_path,
    )
    assert "explicit file sink" in (tmp_path / "nested/logs/run.log").read_text()
