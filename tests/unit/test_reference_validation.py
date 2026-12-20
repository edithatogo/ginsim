from __future__ import annotations

import json
from typing import TYPE_CHECKING

from scripts.validate_references import ReferenceValidator

if TYPE_CHECKING:
    from pathlib import Path


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_reference_validator_resolves_aliases_and_internal_sources(tmp_path: Path) -> None:
    references_file = tmp_path / "study" / "references" / "references.json"
    alias_file = tmp_path / "study" / "references" / "reference_key_aliases.json"

    references_payload = {
        "references": [
            {"id": "mcguire2019"},
            {"id": "fsc2019"},
        ]
    }
    references_file.parent.mkdir(parents=True, exist_ok=True)
    references_file.write_text(json.dumps(references_payload), encoding="utf-8")
    alias_file.write_text(
        json.dumps(
            {
                "mcguire_perceived_discrimination_testing_2019": "mcguire2019",
                "Authors' analysis based on policy documents": None,
            }
        ),
        encoding="utf-8",
    )

    write_text(
        tmp_path / "context" / "evidence.yaml",
        'source: "mcguire_perceived_discrimination_testing_2019"\nsource: "Authors\' analysis based on policy documents"',
    )
    write_text(tmp_path / "docs" / "paper.md", "Policy summary [@fsc2019].\n")

    validator = ReferenceValidator(references_file, alias_file, tmp_path)
    report = validator.run()

    assert report.unresolved_keys == set()
    assert report.missing_alias_targets == {}
    assert report.resolved_keys == {"mcguire2019", "fsc2019"}
    assert report.internal_only_keys == {"Authors' analysis based on policy documents"}
    assert report.unused_reference_ids == set()


def test_reference_validator_reports_unresolved_keys(tmp_path: Path) -> None:
    references_file = tmp_path / "study" / "references" / "references.json"
    alias_file = tmp_path / "study" / "references" / "reference_key_aliases.json"
    references_file.parent.mkdir(parents=True, exist_ok=True)
    references_file.write_text(
        json.dumps({"references": [{"id": "mcguire2019"}]}), encoding="utf-8"
    )
    alias_file.write_text("{}", encoding="utf-8")

    write_text(
        tmp_path / "configs" / "calibration.yaml",
        'source: "unknown_reference_key_2026"\n',
    )

    validator = ReferenceValidator(references_file, alias_file, tmp_path)
    report = validator.run()

    assert report.unresolved_keys == {"unknown_reference_key_2026"}
    assert report.resolved_keys == set()
    assert report.unused_reference_ids == {"mcguire2019"}


def test_reference_validator_does_not_suppress_literal_key(tmp_path: Path) -> None:
    """The syntax example fix must not hide a genuine missing citation named key."""
    references_file = tmp_path / "study" / "references" / "references.json"
    alias_file = tmp_path / "study" / "references" / "reference_key_aliases.json"
    write_text(references_file, '{"references": []}')
    write_text(alias_file, "{}")

    validator = ReferenceValidator(references_file, alias_file, tmp_path)
    assert validator.extract_raw_keys("A policy claim [@key].", ".md") == {"key"}
    assert validator.extract_raw_keys("citation_key: key", ".yaml") == {"key"}

    write_text(tmp_path / "docs" / "paper.md", "A policy claim [@key].\n")
    report = validator.run()
    assert report.unresolved_keys == {"key"}


def test_reference_validator_excludes_local_only_documents(tmp_path: Path) -> None:
    references_file = tmp_path / "study" / "references" / "references.json"
    alias_file = tmp_path / "study" / "references" / "reference_key_aliases.json"
    write_text(references_file, '{"references": [{"id": "public2026"}]}')
    write_text(alias_file, "{}")
    write_text(tmp_path / "docs" / "paper.md", "A policy claim [@public2026].\n")
    write_text(tmp_path / "local_only" / "notes.md", "Private draft [@unfinished2026].\n")

    report = ReferenceValidator(references_file, alias_file, tmp_path).run()

    assert report.files_scanned == 1
    assert report.resolved_keys == {"public2026"}
    assert report.unresolved_keys == set()
