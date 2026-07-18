"""Point d'entrée principal de l'application Comic Vault."""

from comic_vault.gui.app import default_preferences_path, run


def main() -> None:
    """Lance l'application Comic Vault."""
    run(default_preferences_path())


if __name__ == "__main__":
    main()
