"""Tests RED Sprint 12 pour la persistance des preferences utilisateur."""

from __future__ import annotations

from pathlib import Path

import pytest

from comic_vault.core.preferences import Preferences, load_preferences, save_preferences


class TestPreferencesPersistence:
    """Specifie le comportement de persistance des preferences."""

    def test_load_defaults_when_file_missing(self, tmp_path: Path) -> None:
        config_path = tmp_path / "preferences.json"

        preferences = load_preferences(config_path)

        assert preferences.theme == "dark"
        assert preferences.is_double_page_mode is False
        assert preferences.last_archive_path is None
        assert preferences.last_page_index == 0

    def test_save_then_load_roundtrip(self, tmp_path: Path) -> None:
        config_path = tmp_path / "preferences.json"

        original = Preferences(
            theme="light",
            is_double_page_mode=True,
            last_archive_path="C:/Comics/Batman.cbz",
            last_page_index=12,
            schema_version=1,
        )

        save_preferences(config_path, original)
        loaded = load_preferences(config_path)

        assert loaded == original

    def test_load_migrates_legacy_v0_payload(self, tmp_path: Path) -> None:
        config_path = tmp_path / "preferences.json"
        config_path.write_text(
            """
            {
              "theme": "dark",
              "last_archive_path": "C:/Comics/legacy.cbz",
              "last_page_index": 4
            }
            """.strip(),
            encoding="utf-8",
        )

        preferences = load_preferences(config_path)

        assert preferences.schema_version == 1
        assert preferences.theme == "dark"
        assert preferences.last_archive_path == "C:/Comics/legacy.cbz"
        assert preferences.last_page_index == 4
        assert preferences.is_double_page_mode is False

    @pytest.mark.parametrize(
        ("raw_payload", "expected_message"),
        [
            (
                '{"schema_version": 1, "theme": "sepia", "last_page_index": 0}',
                "theme",
            ),
            (
                '{"schema_version": 1, "theme": "dark", "last_page_index": -1}',
                "last_page_index",
            ),
        ],
    )
    def test_load_rejects_invalid_values(
        self,
        tmp_path: Path,
        raw_payload: str,
        expected_message: str,
    ) -> None:
        config_path = tmp_path / "preferences.json"
        config_path.write_text(raw_payload, encoding="utf-8")

        with pytest.raises(ValueError, match=expected_message):
            load_preferences(config_path)
