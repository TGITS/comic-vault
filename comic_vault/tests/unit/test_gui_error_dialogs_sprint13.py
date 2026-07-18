"""Tests Sprint 13 pour la gestion d'erreurs orientee utilisateur."""

from __future__ import annotations

from comic_vault.core.archive import ArchiveError, DependencyError, UnsupportedFormatError
from comic_vault.gui.app import AppState
from comic_vault.gui.windows.error_dialog import ErrorCategory, ErrorInfo, classify_error
from comic_vault.gui.windows.main_window import MainWindow


class TestErrorClassification:
    """Valide le mapping Exception -> ErrorCategory -> message/action."""

    def test_classify_dependency_error(self) -> None:
        info = classify_error(DependencyError("unrar absent"))

        assert info.category is ErrorCategory.DEPENDENCY_MISSING
        assert "dependance" in info.user_message.lower()
        assert "installer" in info.suggested_action.lower()

    def test_classify_unsupported_format_error(self) -> None:
        info = classify_error(UnsupportedFormatError("format non supporte"))

        assert info.category is ErrorCategory.UNSUPPORTED_FORMAT
        assert "format" in info.user_message.lower()

    def test_classify_archive_error(self) -> None:
        info = classify_error(ArchiveError("archive corrompue"))

        assert info.category is ErrorCategory.INVALID_ARCHIVE
        assert "archive" in info.user_message.lower()

    def test_classify_file_exists_error(self) -> None:
        info = classify_error(FileExistsError("deja existe"))

        assert info.category is ErrorCategory.FILE_CONFLICT
        assert "existe" in info.user_message.lower()

    def test_classify_fallback_unknown(self) -> None:
        info = classify_error(RuntimeError("boom"))

        assert info.category is ErrorCategory.UNKNOWN
        assert "inattendue" in info.user_message.lower()


class TestMainWindowErrorIntegration:
    """Valide la propagation d'une erreur vers l'etat global de l'UI."""

    def test_report_error_updates_state(self) -> None:
        state = AppState()
        window = MainWindow(state)

        info = window.report_error(UnsupportedFormatError(".pdf"))

        assert isinstance(info, ErrorInfo)
        assert info.category is ErrorCategory.UNSUPPORTED_FORMAT
        assert state.last_error is info
