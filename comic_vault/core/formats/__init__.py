"""
Sous-package des implémentations concrètes de formats d'archives.

Chaque module de ce package implémente la classe abstraite ``Archive``
définie dans ``comic_vault.core.archive`` pour un format spécifique.

Modules :
    cbz: Format CBZ (ZIP) — lecture et écriture
    cbr: Format CBR (RAR) — lecture seule
    cb7: Format CB7 (7-Zip) — lecture et écriture

Utiliser la factory ``open_archive()`` du module parent plutôt
qu'instancier directement ces classes.
"""
