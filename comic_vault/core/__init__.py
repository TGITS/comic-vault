"""
Sous-package core — Logique métier de Comic Vault.

Ce package contient toute la logique de traitement des archives
et des images, sans aucune dépendance vers la couche GUI.

Modules :
    archive:    Interface abstraite ``Archive`` et factory ``open_archive``.
    metadata:   Dataclass ``ComicInfo`` et sérialisation XML.
    image_ops:  Fonctions de transformation d'images via Pillow.
    formats/:   Implémentations concrètes (cbz, cbr, cb7).
"""
