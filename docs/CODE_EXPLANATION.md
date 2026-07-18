# Documentation Technique — Fonctionnement du code

Ce document explique l'organisation interne de Comic Vault et ses flux
principaux d'exécution, avec des diagrammes Mermaid pour accélérer la
prise en main du code.

---

## 1. Vue d'ensemble

Le projet est organisé en deux couches principales :

- `core/` : logique métier pure (archives, métadonnées, image)
- `gui/` : orchestration interface utilisateur et navigation

Le coeur métier peut être testé sans GUI. La GUI pilote le coeur via `AppState`.

---

## 2. Diagramme de classes

```mermaid
classDiagram
    class Archive {
      <<abstract>>
      +Path path
      +bool is_open
      +int page_count
      +open()
      +close()
      +list_pages() list~str~
      +get_page(index) bytes
      +get_metadata() ComicInfo
    }

    class CbzArchive
    class CbrArchive
    class Cb7Archive

    Archive <|-- CbzArchive
    Archive <|-- CbrArchive
    Archive <|-- Cb7Archive

    class ComicInfo {
      +str? title
      +str? series
      +str? number
      +int? volume
      +int? year
      +int? month
      +str? writer
      +int? page_count
      +from_xml_string(xml) ComicInfo
      +to_xml_string() str
      +to_xml_file(path)
    }

    class CbzWriter {
      +create(image_paths, metadata, destination)
      +update_metadata(archive_path, metadata)
    }

    class AppState {
      +Archive? current_archive
      +int current_page_index
      +ComicInfo? current_metadata
      +reset()
      +open_archive(path)
    }

    class MainWindow {
      +build()
      +bind_reader(reader)
      +handle_shortcut(key)
    }

    class ReaderWindow {
      +build()
      +show_page(index)
      +_on_next_page()
      +_on_prev_page()
    }

    class MetadataEditor {
      +build()
      +populate() dict~str,str~
      +set_draft(values)
      +_on_save()
      +_on_cancel()
    }

    class ArchiveInspector {
      +inspect(archive) list~dict~
    }

    class ArchiveCreator {
      +create_from_directory(source, destination, metadata)
    }

    class BatchConverter {
      +convert_archive(archive, destination, target_format, quality)
    }

    class FileBrowser {
      +show()
      +_on_selected(sender, app_data)
    }

    class PageNavigator {
      +set_current(index)
      +set_total(total)
      +_on_prev()
      +_on_next()
      +_on_goto(sender, value)
    }

    AppState --> Archive : utilise
    MainWindow --> AppState : met a jour
    MainWindow --> ReaderWindow : pilote
    ReaderWindow --> AppState : lit/maj
    MetadataEditor --> AppState : lit/maj metadata
    MetadataEditor --> CbzWriter : update_metadata()
    ArchiveInspector --> Archive : list/get_page
    ArchiveCreator --> CbzWriter : create()
    BatchConverter --> CbzWriter : create()
    FileBrowser --> AppState : ouvre archive
    CbzWriter --> ComicInfo : serialise XML
```

---

## 3. Diagramme de séquence — ouverture et affichage d'un comic

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant MW as MainWindow
    participant FB as FileBrowser
    participant ST as AppState
    participant FAC as open_archive()
    participant AR as Archive concret
    participant RW as ReaderWindow

    User->>MW: Ouvrir un fichier
    MW->>FB: show()
    FB-->>MW: _on_selected(path)
    MW->>ST: open_archive(path)
    ST->>FAC: open_archive(path)
    FAC-->>ST: CbzArchive/CbrArchive/Cb7Archive
    ST->>AR: open()
    ST->>AR: get_metadata()
    ST->>ST: current_page_index = 0
    ST-->>MW: etat mis a jour
    MW->>RW: show_page(0)
    RW->>AR: get_page(0)
    RW->>RW: _load_texture(bytes)
    RW-->>User: page 1 affichee
```

---

## 4. Diagramme d'activité — navigation clavier

```mermaid
flowchart TD
    A[Evenement clavier] --> B{Touche}
    B -->|right| C[ReaderWindow on_next_page]
    B -->|left| D[ReaderWindow on_prev_page]
    B -->|escape| E[MainWindow on_close]
    B -->|autre| F[Ignorer]

    C --> G{Derniere page atteinte ?}
    G -->|non| H[show_page index+1]
    G -->|oui| I[Rester sur page courante]

    D --> J{Premiere page atteinte ?}
    J -->|non| K[show_page index-1]
    J -->|oui| L[Rester sur page courante]

    E --> M[Fermer archive si ouverte]
    M --> N[AppState reset]
```

---

## 5. Flux d'ecriture CBZ (Sprint 3)

- `CbzWriter.create()` construit une archive ZIP a partir d'une liste d'images.
- `CbzWriter.update_metadata()` reconstruit une archive temporaire en remplacant `ComicInfo.xml` puis remplace le fichier original.
- `CbzArchive` valide ensuite le roundtrip lecture des pages et metadonnees.

---

## 6. Extension vers Sprint 5

Sprint 5 ajoute les workflows GUI avances sans casser les invariants actuels :

- Tests RED -> GREEN -> REFACTOR sur UC-03 a UC-06
- `MetadataEditor` branche sur `CbzWriter.update_metadata()`
- `ArchiveInspector` utilise `Archive.list_pages()` + `get_image_info()`
- `ArchiveCreator` trie les images puis appelle `CbzWriter.create()`
- `BatchConverter` utilise `batch_convert()` puis reconstruit un CBZ

### 6.1 Sequence — sauvegarde des metadonnees

```mermaid
sequenceDiagram
  actor User as Utilisateur
  participant ME as MetadataEditor
  participant ST as AppState
  participant CW as CbzWriter

  User->>ME: Modifier les champs
  User->>ME: Sauvegarder
  ME->>ST: lire current_archive
  ME->>ME: construire ComicInfo depuis draft
  ME->>CW: update_metadata(archive_path, metadata)
  CW-->>ME: ecriture ComicInfo.xml terminee
  ME->>ST: current_metadata = metadata
  ME-->>User: sauvegarde terminee
```

### 6.2 Sequence — conversion en lot

```mermaid
sequenceDiagram
  actor User as Utilisateur
  participant BC as BatchConverter
  participant AR as Archive
  participant OPS as batch_convert()
  participant CW as CbzWriter

  User->>BC: convert_archive(target_format, quality)
  BC->>AR: list_pages()
  loop pour chaque page
    BC->>AR: get_page(index)
  end
  BC->>OPS: batch_convert(images, format, quality, callback)
  OPS-->>BC: images converties + progression
  BC->>CW: create(image_paths temporaires, metadata, destination)
  CW-->>BC: CBZ ecrit
  BC-->>User: resultat conversion + progression
```

---

## 7. Extension vers Sprint 6 (implémenté)

Sprint 6 ajoute une couche bibliothèque locale au-dessus des archives déjà supportées.

### 7.1 Architecture cible

```mermaid
classDiagram
    class LibraryEntry {
      +Path archive_path
      +str archive_type
      +str file_name
      +int file_size
      +str? title
      +str? series
      +str indexed_at
    }

    class LibraryScanner {
      +scan_directory(root) list~LibraryEntry~
    }

    class LibraryRepository {
      +upsert_entries(entries)
      +list_entries() list~LibraryEntry~
      +clear()
    }

    class LibraryService {
      +scan_and_index(root)
      +list_library() list~LibraryEntry~
    }

    class AppState {
      +configure_library(database_path)
      +scan_library(source_root, database_path)
      +list_library_entries() list~LibraryEntry~
    }

    class LibraryWindow {
      +build()
      +scan_directory(source_root, database_path)
      +list_entries() list~LibraryEntry~
    }

    class MainWindow {
      +bind_library(library)
      +_on_scan_library(source_root, database_path)
    }

    LibraryService --> LibraryScanner : utilise
    LibraryService --> LibraryRepository : persiste
    LibraryWindow --> AppState : lit/maj
    MainWindow --> LibraryWindow : delegue scan
```

### 7.2 Sequence — scan puis index

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant GUI as UI Bibliotheque
    participant LS as LibraryService
    participant SC as LibraryScanner
    participant REPO as LibraryRepository

    User->>GUI: Choisir repertoire
    GUI->>LS: scan_and_index(path)
    LS->>SC: scan_directory(path)
    SC-->>LS: entries detectees
    LS->>REPO: upsert_entries(entries)
    REPO-->>LS: index mis a jour
    LS-->>GUI: resume scan
```

### 7.3 Activity — flux complet Sprint 6

```mermaid
flowchart TD
  A[Selection repertoire] --> B[LibraryWindow.scan_directory]
  B --> C[AppState.scan_library]
  C --> D[LibraryService.scan_and_index]
  D --> E[LibraryRepository upsert SQLite]
  E --> F[AppState.library_entries mises a jour]
  F --> G[Liste GUI disponible]
```

### 7.4 Validation technique

- Tests RED confirmés avant implémentation (`ModuleNotFoundError` attendu).
- GREEN validé sur `core/library.py`.
- Intégration GUI validée via `test_gui_sprint6.py`.

---

## 8. Extension vers Sprint 7 (implémenté)

Sprint 7 ajoute un enrichissement de métadonnées depuis ComicVine avec fusion non destructive.

### 8.1 Architecture Sprint 7

```mermaid
classDiagram
    class ComicVineIssue {
      +str? title
      +str? series
      +str? issue_number
      +str? summary
      +str? writer
      +str? publisher
      +int? year
      +int? month
    }

    class ComicVineClient {
      +search_first_issue(query) ComicVineIssue?
    }

    class MetadataEnricher {
      +enrich(metadata, query) ComicInfo
    }

    class MetadataEditor {
      +enrich_from_comicvine(enricher, query)
    }

    MetadataEnricher --> ComicVineClient : interroge
    MetadataEditor --> MetadataEnricher : delegue
    MetadataEnricher --> ComicInfo : fusionne
```

### 8.2 Sequence — enrichissement depuis l'éditeur

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant ME as MetadataEditor
    participant EN as MetadataEnricher
    participant CV as ComicVineClient

    User->>ME: Saisir requete
    User->>ME: Enrichir
    ME->>EN: enrich(current_metadata, query)
    EN->>CV: search_first_issue(query)
    CV-->>EN: issue ou None
    EN-->>ME: ComicInfo fusionne
    ME->>ME: maj state.current_metadata + draft
    ME-->>User: champs pre-remplis
```

### 8.3 Activity — fusion non destructive

```mermaid
flowchart TD
    A[Champ local present ?] -->|oui| B[Conserver valeur locale]
    A -->|non| C[Prendre valeur ComicVine]
    B --> D[Composer ComicInfo final]
    C --> D[Composer ComicInfo final]
```

---

## 9. Tests en place et points d'attention

Le projet suit une approche TDD stricte. Les tests servent a la fois de garde-fous
de non-regression et de specification executable des comportements attendus.

### 9.1 Panorama des tests

- Tests unitaires coeur (`comic_vault/tests/unit/`) :
  - `test_metadata.py` valide le parsing/sauvegarde `ComicInfo`.
  - `test_archive.py` couvre les readers `CBZ`, `CB7`, `CBR` et la factory `open_archive()`.
  - `test_image_ops.py` couvre conversion, resize, thumbnail, infos image, batch conversion.
  - `test_gui.py`, `test_gui_sprint5.py`, `test_gui_sprint6.py`, `test_gui_sprint8.py`, `test_gui_sprint9.py`
    couvrent l'etat applicatif, la navigation, les workflows GUI, l'integration
    bibliotheque locale, le mode double-page et le glisser-deposer.
  - `test_gui_sprint11.py` valide la gestion des thèmes clair/sombre.
  - `test_library_sprint6.py` valide scanner, repository SQLite et service de bibliotheque.
  - `test_metadata_enrichment_sprint7.py` valide la fusion non destructive ComicVine.
  - `test_archive_conversion_sprint10.py` valide les conversions `CB7 <-> CBZ`.
- Tests d'integration (`comic_vault/tests/integration/`) :
  - `test_cbz_roundtrip.py` garantit le flux ecriture/lecture CBZ complet (pages + metadonnees).

### 9.2 Pourquoi certains tests sont plus difficiles a lire

- Multiples couches testees en meme temps :
  - Certains tests GUI verifient un enchainement `Window -> AppState -> Core`.
  - Il faut lire l'effet final sur l'etat (`current_archive`, `current_metadata`, index de page)
    plutot que chercher un retour direct de methode.
- Presence de fixtures binaires (CBZ/CB7/CBR) :
  - Les archives de test contiennent des images 1x1 et parfois `ComicInfo.xml`.
  - Le comportement attendu depend de la presence/absence de metadonnees dans ces fichiers.
- Dependances externes encapsulees :
  - Le support `CBR` depend de `rarfile` et du binaire `unrar`.
  - Les tests utilisent des doubles (mocks/fakes) pour rester deterministes meme sans
    environnement systeme complet.
- Tests RED initiaux volontairement en echec :
  - Dans le cycle TDD, un premier echec est normal et recherche.
  - Il ne faut pas interpreter ces echecs comme des regressions tant que la phase GREEN
    n'a pas ete appliquee.

### 9.3 Strategie de lecture recommandee

1. Lire d'abord le nom du test pour identifier l'intention fonctionnelle.
2. Repérer la phase AAA (Arrange, Act, Assert) dans le corps du test.
3. Verifier les invariants d'etat plutot que l'implementation interne.
4. Revenir ensuite sur le code de production pour confirmer le contrat couvre.

```mermaid
flowchart LR
  A[Nom du test] --> B[Arrange: setup fixture et etat]
  B --> C[Act: appel methode/workflow]
  C --> D[Assert: resultat + invariants]
  D --> E[Lien avec comportement metier]
```

### 9.4 Difficultes recurrentes et interpretation

- `ModuleNotFoundError` en phase RED : attendu quand un module sprint n'est pas encore cree.
- `NotImplementedError` en phase RED : attendu avant l'implementation GREEN.
- Echec lie a un outil externe (`unrar`, extraction 7z) :
  - verifier si le test cible un mock ou un vrai environnement.
  - verifier si l'erreur attendue est une `DependencyError`.
- Ecart d'ordre de pages :
  - verifier que le tri des pages est explicite dans le reader cible.

---

## 10. Extension vers Sprint 8 (implémenté)

Sprint 8 ajoute le mode immersif plein écran et la lecture double-page.

### 10.1 Architecture logique Sprint 8

```mermaid
classDiagram
    class AppState {
      +bool is_fullscreen_mode
      +bool is_double_page_mode
      +toggle_fullscreen_mode() bool
      +toggle_double_page_mode() bool
    }

    class MainWindow {
      +handle_shortcut(key)
    }

    class ReaderWindow {
      +get_visible_page_indexes() tuple~int,...~
      +_on_next_page()
      +_on_prev_page()
      +_page_step() int
    }

    MainWindow --> AppState : toggle f/d
    ReaderWindow --> AppState : lit mode actif
```

### 10.2 Sequence — bascule mode double-page

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant MW as MainWindow
    participant ST as AppState
    participant RW as ReaderWindow

    User->>MW: appuie sur d
    MW->>ST: toggle_double_page_mode()
    ST-->>MW: true/false
    User->>RW: navigation next/prev
    RW->>RW: calcule step = 2 si mode actif
    RW->>ST: met a jour current_page_index
```

### 10.3 Activity — calcul pages visibles

```mermaid
flowchart TD
    A[ReaderWindow.get_visible_page_indexes] --> B{Mode double-page actif ?}
    B -->|non| C[Retourner current_index]
    B -->|oui| D{Page suivante existe ?}
    D -->|oui| E[Retourner current_index + current_index+1]
    D -->|non| F[Retourner seulement current_index]
```

---

## 11. Extension vers Sprint 9 (implémenté)

Sprint 9 ajoute le support du glisser-deposer avec normalisation et filtrage des chemins.

### 11.1 Architecture Sprint 9

```mermaid
classDiagram
    class FileBrowser {
      +parse_drop_paths(payload) list~Path~
    }

    class MainWindow {
      +_on_drop_files(dropped_paths) Path?
    }

    class AppState {
      +open_archive(path)
    }

    MainWindow --> FileBrowser : normalise et filtre
    MainWindow --> AppState : ouvre le premier fichier valide
```

### 11.2 Sequence — drop multi-fichiers

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant MW as MainWindow
    participant FB as FileBrowser
    participant ST as AppState

    User->>MW: Drop [note.txt, one.cb7, two.cbz]
    MW->>FB: parse_drop_paths(payload)
    FB-->>MW: [one.cb7, two.cbz]
    MW->>ST: open_archive(one.cb7)
    ST-->>MW: état mis à jour
```

### 11.3 Activity — sélection après drop

```mermaid
flowchart TD
    A[Payload drop reçu] --> B[Normaliser en liste de Path]
    B --> C[Filtrer extensions supportées]
    C --> D{Liste vide ?}
    D -->|oui| E[Ne rien faire]
    D -->|non| F[Ouvrir le premier fichier]
```

---

## 12. Extension vers Sprint 10 (implémenté)

Sprint 10 ajoute le service de conversion `CB7 <-> CBZ` côté coeur applicatif.

### 12.1 Architecture Sprint 10

```mermaid
classDiagram
    class ArchiveConversion {
      +convert_archive(source, destination) Path
      -_write_cbz(page_names, page_bytes, metadata, destination)
    }

    class Cb7Writer {
      +create(page_names, page_bytes, metadata, destination)
    }

    class Archive {
      +list_pages() list~str~
      +get_page(index) bytes
      +get_metadata() ComicInfo?
    }

    ArchiveConversion --> Archive : lit source via open_archive
    ArchiveConversion --> Cb7Writer : ecrit destination .cb7
```

### 12.2 Sequence — conversion CB7 vers CBZ

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant AC as convert_archive
    participant AR as Archive source
    participant ZIP as _write_cbz

    User->>AC: convert_archive(in.cb7, out.cbz)
    AC->>AR: open_archive(in.cb7) + open()
    AC->>AR: list_pages()
    loop pour chaque page
      AC->>AR: get_page(index)
    end
    AC->>AR: get_metadata()
    AR-->>AC: pages + metadata
    AC->>ZIP: ecriture out.cbz
    ZIP-->>AC: archive creee
    AC-->>User: chemin destination
```

### 12.3 Activity — choix du writer cible

```mermaid
flowchart TD
    A[convert_archive(source, destination)] --> B{Extension destination}
    B -->|.cbz| C[_write_cbz]
    B -->|.cb7| D[Cb7Writer.create]
    B -->|autre| E[UnsupportedFormatError]
    C --> F[Retour destination]
    D --> F[Retour destination]
```

---

## 13. Extension vers Sprint 11 (implémenté)

Sprint 11 ajoute un système de thèmes visuels `dark` et `light` dans l'état GUI.

### 13.1 Architecture Sprint 11

```mermaid
classDiagram
    class AppState {
      +ThemeName current_theme
      +set_theme(theme) ThemeName
      +toggle_theme() ThemeName
      +get_theme_palette() dict~str, tuple~int,int,int~~
    }

    class MainWindow {
      +handle_shortcut(key)
    }

    MainWindow --> AppState : toggle_theme via touche t
```

### 13.2 Sequence — bascule de thème via clavier

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant MW as MainWindow
    participant ST as AppState

    User->>MW: appuie sur t
    MW->>ST: toggle_theme()
    ST-->>MW: light
    User->>MW: appuie sur t
    MW->>ST: toggle_theme()
    ST-->>MW: dark
```

### 13.3 Activity — application de thème

```mermaid
flowchart TD
    A[Demande de thème] --> B{Valeur supportée ?}
    B -->|non| C[ValueError]
    B -->|oui| D[Mettre a jour current_theme]
    D --> E[Exposer palette active]
```

---

## 14. Extension vers Sprint 12 (implémenté)

Sprint 12 introduit la persistance des préférences et un rendu de thème résolu
avec fallback explicite des tokens visuels.

### 14.1 Architecture Sprint 12

```mermaid
classDiagram
    class Preferences {
      +ThemeName theme
      +bool is_double_page_mode
      +str|None last_archive_path
      +int last_page_index
      +int schema_version
      +to_dict()
    }

    class PreferencesModule {
      +load_preferences(path)
      +save_preferences(path, preferences)
    }

    class AppState {
      +apply_preferences(preferences)
      +export_preferences()
      +get_resolved_theme_palette()
    }

    class MainWindow {
      +resolve_visual_theme()
    }

    class ReaderWindow {
      +resolve_visual_theme()
    }

    PreferencesModule --> Preferences
    AppState --> Preferences
    MainWindow --> AppState
    ReaderWindow --> AppState
```

### 14.2 Sequence — chargement au démarrage

```mermaid
sequenceDiagram
    participant RUN as run()
    participant PM as preferences
    participant ST as AppState
    participant MW as MainWindow

    RUN->>ST: AppState()
    RUN->>PM: load_preferences(path)
    PM-->>RUN: Preferences
    RUN->>ST: apply_preferences(preferences)
    RUN->>MW: MainWindow(state)
    MW->>ST: resolve_visual_theme()
    ST-->>MW: palette resolue
```

### 14.3 Activity — résolution de palette

```mermaid
flowchart TD
    A[Theme actif] --> B[Lire palette active]
    B --> C[Pour chaque token critique]
    C --> D{Token present ?}
    D -->|oui| E[Utiliser token actif]
    D -->|non| F[Fallback token dark]
    E --> G[Palette resolue]
    F --> G
```

### 14.4 Tests Sprint 12

- `test_preferences_sprint12.py` couvre le cycle complet de persistance :
  défauts, roundtrip, migration legacy, validation stricte.
- `test_gui_sprint12.py` couvre le rendu thème résolu :
  tokens `dark`, tokens `light`, restauration après redémarrage simulé,
  fallback de palette incomplète.

---

## 15. Extension vers Sprint 13 (implémenté)

Sprint 13 introduit un pipeline d'erreurs orienté utilisateur :
classification métier, message actionnable et propagation dans l'état global.

### 15.1 Architecture Sprint 13

```mermaid
classDiagram
    class ErrorCategory {
      <<enumeration>>
      DEPENDENCY_MISSING
      UNSUPPORTED_FORMAT
      INVALID_ARCHIVE
      FILE_CONFLICT
      UNKNOWN
    }

    class ErrorInfo {
      +ErrorCategory category
      +str user_message
      +str suggested_action
      +str technical_details
    }

    class ErrorDialogModule {
      +classify_error(exc) ErrorInfo
    }

    class AppState {
      +ErrorInfo|None last_error
      +set_error(error)
      +clear_error()
    }

    class MainWindow {
      +report_error(exc) ErrorInfo
    }

    ErrorDialogModule --> ErrorInfo
    MainWindow --> ErrorDialogModule
    MainWindow --> AppState
```

### 15.2 Sequence — report d'erreur

```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant ED as classify_error
    participant ST as AppState

    MW->>ED: report_error(exc)
    ED-->>MW: ErrorInfo
    MW->>ST: set_error(error_info)
    ST-->>MW: last_error mis a jour
```

### 15.3 Activity — classification des exceptions

```mermaid
flowchart TD
    A[Exception recue] --> B{Type exception}
    B -->|DependencyError| C[DEPENDENCY_MISSING]
    B -->|UnsupportedFormatError| D[UNSUPPORTED_FORMAT]
    B -->|ArchiveError| E[INVALID_ARCHIVE]
    B -->|FileExistsError| F[FILE_CONFLICT]
    B -->|autre| G[UNKNOWN]
    C --> H[Construire ErrorInfo]
    D --> H
    E --> H
    F --> H
    G --> H
```

### 15.4 Tests Sprint 13

- `test_gui_error_dialogs_sprint13.py` valide :
  - mapping de toutes les catégories cibles
  - fallback `UNKNOWN`
  - intégration `MainWindow.report_error()` -> `AppState.last_error`

---

## 16. Extension vers Sprint 14 (implémenté)

Sprint 14 introduit la recherche multi-critères et le tri déterministe dans la
bibliothèque locale.

### 16.1 Architecture Sprint 14

```mermaid
classDiagram
    class LibraryRepository {
      +search_entries(query, archive_type, year, sort_by, descending) list~LibraryEntry~
    }

    class LibraryService {
      +search_library(query, archive_type, year, sort_by, descending) list~LibraryEntry~
    }

    class LibrarySortBy {
      <<type>>
      file_name | indexed_at
    }

    LibraryService --> LibraryRepository : delegue
```

### 16.2 Sequence — recherche filtrée

```mermaid
sequenceDiagram
    actor User as Utilisateur
    participant GUI as Couche GUI
    participant LS as LibraryService
    participant REPO as LibraryRepository

    User->>GUI: recherche + filtres
    GUI->>LS: search_library(query, archive_type, year, sort_by, descending)
    LS->>REPO: search_entries(...)
    REPO-->>LS: list[LibraryEntry]
    LS-->>GUI: list[LibraryEntry]
```

### 16.3 Activity — construction requête SQL

```mermaid
flowchart TD
    A[Entrée filtres] --> B[Normaliser archive_type/query]
    B --> C[Assembler conditions WHERE]
    C --> D[Assembler ORDER BY + archive_path]
    D --> E[Exécuter SQL paramétré]
    E --> F[Mapper rows vers LibraryEntry]
```

### 16.4 Optimisations Sprint 14

- Ajout d'indexes SQLite sur :
  - `archive_type`
  - `indexed_at`
  - `file_name`
- Signature de tri typée (`LibrarySortBy`) pour éviter les valeurs invalides.
- Tri secondaire stable (`archive_path`) pour des résultats déterministes.

### 16.5 Tests Sprint 14

- `test_library_search_sprint14.py` valide :
  - filtre par format
  - filtre combiné texte + année
  - tri nom/date ascendant-descendant
  - délégation service vers repository

---

## 17. Extension vers Sprint 15 (implémenté)

Sprint 15 introduit une file de jobs et un adaptateur GUI pour orchestrer les
tâches longues.

### 17.1 Architecture Sprint 15

```mermaid
classDiagram
    class JobQueue {
      +enqueue(name, task) str
      +run_next() JobSnapshot?
      +cancel(job_id)
      +get_job(job_id) JobSnapshot
    }

    class _JobScheduler {
      +schedule(job_id)
      +pop_next() str?
    }

    class _JobWorker {
      +run(record)
    }

    class JobManager {
      +submit(name, task) str
      +run_next() JobSnapshot?
      +cancel(job_id)
    }

    class AppState {
      +schedule_library_scan_job(source_root, database_path) str
      +schedule_conversion_job(name, task) str
      +schedule_enrichment_job(name, task) str
      +run_next_job() JobSnapshot?
    }

    JobQueue --> _JobScheduler : utilise
    JobQueue --> _JobWorker : utilise
    JobManager --> JobQueue : adapte
    AppState --> JobManager : orchestre
```

### 17.2 Sequence — exécution d'un job

```mermaid
sequenceDiagram
    participant UI as GUI
    participant ST as AppState
    participant JM as JobManager
    participant JQ as JobQueue
    participant SCH as _JobScheduler
    participant WRK as _JobWorker

    UI->>ST: schedule_*_job(...)
    ST->>JM: submit(name, task)
    JM->>JQ: enqueue(name, task)

    UI->>ST: run_next_job()
    ST->>JM: run_next()
    JM->>JQ: run_next()
    JQ->>SCH: pop_next()
    JQ->>WRK: run(record)
    WRK-->>JQ: status + progress + result/error
    JQ-->>JM: JobSnapshot
    JM-->>ST: JobSnapshot
```

### 17.3 Activity — transitions d'état

```mermaid
flowchart TD
    A[pending] --> B{Annulé avant run ?}
    B -->|oui| C[cancelled]
    B -->|non| D[running]
    D --> E{Exception ?}
    E -->|oui| F[error]
    E -->|non| G[done]
```

---

## 18. Extension vers Sprint 16 (implémenté)

Sprint 16 ajoute un cache de miniatures LRU et une instrumentation de
performance de la grille bibliothèque.

### 18.1 Architecture Sprint 16

```mermaid
classDiagram
    class ThumbnailCache {
      +store(source_path, thumbnail_bytes)
      +get(source_path) bytes?
      +stats() ThumbnailCacheStats
    }

    class ThumbnailCacheStats {
      +int hits
      +int misses
      +int invalidations
      +int evictions
      +float hit_ratio
    }

    class ThumbnailGrid {
      +get_or_create(source_path, image_bytes) bytes
      +stats() ThumbnailCacheStats
      +performance_stats() ThumbnailGridStats
    }

    class ThumbnailGridStats {
      +int generation_count
      +float total_generation_time_ms
      +float average_generation_time_ms
      +float hit_ratio
    }

    ThumbnailGrid --> ThumbnailCache
    ThumbnailGridStats --> ThumbnailCacheStats
```

### 18.2 Sequence — hit/miss cache

```mermaid
sequenceDiagram
    participant LW as LibraryWindow
    participant TG as ThumbnailGrid
    participant TC as ThumbnailCache

    LW->>TG: get_entry_thumbnail(path, bytes)
    TG->>TC: get(path)
    alt cache hit
      TC-->>TG: thumbnail bytes
    else cache miss
      TG->>TG: generate_thumbnail + timer
      TG->>TC: store(path, thumbnail)
      TC-->>TG: stored
    end
    TG-->>LW: thumbnail bytes
```

### 18.3 Activity — invalidation + éviction

```mermaid
flowchart TD
    A[Lecture cache] --> B{Entrée présente ?}
    B -->|non| C[miss]
    B -->|oui| D{mtime source inchangé ?}
    D -->|non| E[invalidation + suppression]
    D -->|oui| F[hit]
    C --> G[générer miniature]
    E --> G[générer miniature]
    G --> H[store]
    H --> I{capacité dépassée ?}
    I -->|oui| J[éviction LRU]
    I -->|non| K[fin]
    J --> K[fin]
```
