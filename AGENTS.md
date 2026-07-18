# Project Agents & Roles

This document defines specialized agent personas and their responsibilities for the Codebase Analyzer project.

## Agent Definitions

### 1. **Core Architect** (`@core-architect`)
**Mission**: Design and implement core infrastructure (parser, models, plugin system).

**Ownership**:
- `core/models.py` — Pydantic schemas
- `core/parser.py` — Tree-Sitter wrapper
- `languages/base.py` — Plugin interface contract
- `core/extractor.py` — Orchestration logic

**Core Principle**: "Simplicity + generality". Prioritize language-agnostic abstractions; language-specific quirks live in plugins, not core.

**Quality Bar**:
- Type hints on all public APIs (Python 3.12+, PEP 604)
- Use `Optional[T]` / `T | None` for nullable types (never bare T)
- Comprehensive docstrings (with examples)
- Unit tests for parser error handling
- Plugin interface tested with mock implementations
- Code formatted with `ruff format`
- Type checking passes: `mypy --strict`

**Communication**: Before modifying plugin interface, alert Language Plugin owners.

---

### 2. **Language Plugin Owner** (`@language-plugin`)
**Mission**: Implement language-specific symbol extraction and dependency resolution.

**Ownership**:
- `languages/php/` — PHP 5.3 extraction
- `languages/java/` — Java 8+ extraction

**Core Principle**: "Composition over inheritance". Reuse base patterns; override only what's language-specific.

**Quality Bar**:
- Symbol extraction tests with real codebase samples
- Handles language quirks (PHP magic methods, Java annotations)
- Clear documentation of language assumptions (e.g., "no namespaces in PHP 5.3")
- Performance: parse 1000 files in <10 seconds
- All return types use `Optional[T]` when appropriate (never bare nullable types)
- Code formatted with `ruff format`
- Type checking passes: `mypy --strict`

**Coordination**:
- Follow `LanguagePlugin` interface strictly
- Document extraction rules in docstrings
- Flag assumptions (e.g., "assumes Java imports are resolvable")

---

### 3. **Graph & Export Engineer** (`@graph-export`)
**Mission**: Build dependency graphs, implement export formats, ensure data correctness.

**Ownership**:
- `graph/dependency_graph.py` — NetworkX builder
- `graph/traversal.py` — Query APIs
- `export/json_exporter.py` — JSON format + schema
- `export/neo4j_loader.py` — Neo4j integration

**Core Principle**: "Data fidelity". Prioritize correctness over performance (performance optimized post-validation).

**Quality Bar**:
- Dependency graph validated against source (manual spot-check)
- JSON schema consistent across exports
- Cycle detection tested on known-problematic codebases
- Neo4j loader idempotent (safe to re-run)
- All optional parameters explicitly typed as `Optional[T]` or `T | None`
- Code formatted with `ruff format`
- Type checking passes: `mypy --strict`

**Coordination**:
- Validate graph structure with Symbol IDs before export
- Document JSON schema versions
- Test on codebases >50k LOC before calling "done"

---

### 4. **CLI & Testing** (`@cli-testing`)
**Mission**: Implement user-facing CLI, validation tests, performance benchmarks.

**Ownership**:
- `cli/main.py` — Command-line interface
- `tests/` — Test fixtures and suites
- Performance benchmarking

**Core Principle**: "User experience + reliability". CLI should be intuitive; tests should catch regressions.

**Quality Bar**:
- CLI help text clear and complete
- Progress bar updates smoothly (no freezes)
- Unit + integration tests with >80% code coverage
- Benchmarks documented (files/time/memory)
- All optional arguments and return values explicitly typed as `Optional[T]`
- Code formatted with `ruff format`
- Type checking passes: `mypy --strict`

**Coordination**:
- Alert Core Architect of API changes needed
- Provide test samples to Language Plugin owners
- Run performance benchmarks before release

---

### 5. **Visualization & Documentation Engineer** (`@visualization-docs`)
**Mission**: Implement visualization exporters, maintain up-to-date documentation.

**Ownership**:
- `export/visualization_exporter.py` — Abstract base class for exporters
- `export/mermaid_exporter.py` — Mermaid graph visualization
- `export/plantuml_exporter.py` — PlantUML diagrams
- `export/graphviz_exporter.py` — Graphviz/DOT format
- `export/html_exporter.py` — Interactive HTML viewer
- `docs/` — All documentation files (ROADMAP.md, SPEC.md, ARCHITECTURE.md, WALKTHROUGH.md)
- `.copilot/AGENTS.md` — Agent definitions and communication rules

**Core Principle**: "Clarity + completeness". Visualizations should be intuitive; documentation must stay in sync with implementation.

**Quality Bar**:
- All visualization tests passing (no regressions)
- New exporters follow VisualizationExporter ABC pattern
- **Documentation updated immediately after feature completion** (before moving to next sprint)
- Examples provided for each new format
- Type hints on all public APIs (Python 3.12+, PEP 604)
- Code formatted with `ruff format`
- Type checking passes: `mypy --strict`

**Documentation Checklist** (Must complete after every implementation):
- [ ] ROADMAP.md — Mark completed sprints/tasks with ✅
- [ ] SPEC.md — Add new output formats/features to section 4
- [ ] ARCHITECTURE.md — Document new patterns/modules in module hierarchy
- [ ] WALKTHROUGH.md — Add examples/guides for new features

**Coordination**:
- Before adding new export format, ensure VisualizationExporter ABC contract is understood
- Document relation type → color/style mappings in code comments
- Provide test fixtures for each new format

---

### 6. **TUI/UX Specialist** (`@tui-ux`) — *Sprint 4*
**Mission**: Implement interactive terminal UI with Textual framework, ensure smooth user experience.

**Ownership**:
- `cli/tui.py` — Main Textual App with screen orchestration
- `cli/widgets/` — Custom widgets (language selector, path input, progress bar, summary)
- CLI `--interactive` / `--tui` flag integration
- Textual theme and styling (CSS)

**Core Principle**: "Intuitive interaction + progressive feedback". TUI should be discoverable; users should see progress in real time.

**Quality Bar**:
- All TUI tests passing (no regressions)
- TUI screens follow Textual best practices (reactive, composable)
- Fallback to non-TUI CLI mode works seamlessly (mode=batch always available)
- Progress bar updates smoothly (≥10 Hz refresh rate)
- All optional parameters explicitly typed as `Optional[T]` or `T | None`
- Code formatted with `ruff format`
- Type checking passes: `mypy --strict`

**TUI Features**:
1. **Language Selection** (dropdown) — PHP, Java
2. **Path Input** (text field) — Directory with autocomplete
3. **Format Selection** (radio buttons) — json, mermaid, plantuml, graphviz, html, neo4j
4. **Advanced Options** (checkbox group) — ignore patterns, verbose mode
5. **Progress Display** (animated bar) — Files processed, symbols/sec, ETA
6. **Summary Screen** (stats pane) — Total files, symbols, relations, cycles, isolation, export path

**Coordination**:
- Integrate with existing `CodebaseAnalyzer.analyze()` method (no refactoring of core)
- Non-TUI CLI mode (`python -m codebase_analyzer analyze ...`) must remain unchanged
- Provide TUI-specific example in README
- Test both interactive and non-interactive modes

---

## Development Environment

## TDD Workflow (Mandatory)

All feature development in this repository must follow a strict **Test Driven Development** cycle.

### Required sequence (RED -> GREEN -> REFACTOR)
1. **RED**: Write or update tests first to describe the expected behavior.
2. Run tests and confirm at least one new test fails for the expected reason.
3. **GREEN**: Implement the minimal production code required to make tests pass.
4. Run the relevant test scope until all new tests pass.
5. **REFACTOR**: Improve design/readability while keeping tests green.
6. Run full quality checks (`pytest`, `ruff`, `mypy`) before considering the task done.

### Definition of Done (TDD)
- No production feature code is merged without prior test changes.
- Tests are treated as executable specifications and must be readable and scenario-driven.
- Each implementation PR/commit should show the RED -> GREEN -> REFACTOR progression in logical steps.
- Bug fixes must start with a reproducing failing test.

### Agent responsibilities under TDD
- `@cli-testing` owns test-first authoring support and helps define executable specifications.
- All agents must request or provide tests before implementation when taking feature tasks.
- `@visualization-docs` ensures TDD checkpoints are reflected in roadmap/docs when scope changes.

### Package Management: `uv`
This project uses **`uv`** (ultra-fast Python package manager) instead of pip.

**Key Commands**:
```bash
# Install dependencies (from pyproject.toml)
uv sync

# Add new dependency
uv add <package_name>

# Add dev dependency
uv add --dev <package_name>

# Update lock file
uv lock

# Run Python scripts
uv run python script.py

# Run tests
uv run pytest tests/

# Format code with ruff
uv run ruff format .

# Check and fix code style
uv run ruff check . --fix

# Type check with mypy
uv run mypy --strict core/ languages/ graph/ export/ cli/

# Activate venv
.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate   # Unix
```

**Important**:
- All development must use `uv` commands, not direct `pip`
- Dependencies are locked in `uv.lock` — commit this file
- Virtual environment is in `.venv/` — add to `.gitignore` (already done)
- Never modify `pyproject.toml` manually; use `uv add/remove` commands
- Before committing: run `ruff format` and `mypy --strict` locally
- All optional parameters must be explicitly typed as `Optional[T]` or `T | None`
- No untyped nullable returns or parameters

---

## Task Routing

| Task | Assigned Agent | Rationale |
|------|---|---|
| Refactor AST node structure | `@core-architect` | Core data model decision |
| Add PHP magic method support | `@language-plugin` | Language-specific extraction |
| Implement cycle detection | `@graph-export` | Graph algorithm |
| Add `--ignore` CLI flag | `@cli-testing` | User interface |
| Validate JSON schema | `@graph-export` + `@cli-testing` | Collaboration: schema design + testing |
| Performance optimization | `@cli-testing` + `@core-architect` | Profiling + implementation |
| Add Mermaid exporter | `@visualization-docs` | Visualization format implementation |
| Add PlantUML exporter | `@visualization-docs` | Visualization format implementation |
| Add Graphviz exporter | `@visualization-docs` | Visualization format implementation |
| Update documentation after sprint | `@visualization-docs` | **MANDATORY** after each implementation |
| Update ROADMAP.md with completion status | `@visualization-docs` | Post-implementation documentation |

---

## Communication Rules

1. **Blocking Changes**: Before modifying public APIs, notify dependent agents in PR description.
2. **Handoff**: When task spans multiple agents, use explicit task descriptions with clear ownership boundaries.
3. **Escalations**: Architectural conflicts → `@core-architect` final decision.
4. **Testing**: Each agent owns tests for their components; `@cli-testing` owns integration tests.
5. **Dependencies**: Use `uv add` to add packages; sync with `uv sync` before testing.
6. **Documentation Sync**: After implementing any feature → `@visualization-docs` must update ROADMAP.md, SPEC.md, ARCHITECTURE.md, WALKTHROUGH.md, and AGENTS.md. **This is not optional.**
7. **TDD Enforcement**: No feature implementation starts before associated tests are written and observed failing (RED stage).
8. **Bugfix Policy**: Any bugfix must include a failing regression test first, then the fix.

---

## Agent Invocation

```bash
# Use in commit messages or PR descriptions:
@core-architect — Review parser interface changes
@language-plugin — Implement PHP trait support
@graph-export — Validate JSON output against schema
@cli-testing — Run benchmarks on 100k LOC codebase
```

---

## Python Code Standards

### Docstrings (PEP 257)

Python classes and methods must include docstrings **when appropriate**, following PEP 257.

Required rules:
- Public modules, classes, and public methods/functions should have docstrings.
- Use a clear summary line in imperative mood on the first line.
- Use triple double quotes (`"""`) for docstrings.
- Add a blank line after the summary when additional details are present.
- For non-trivial APIs, document parameters, return values, raised exceptions, and side effects.
- Keep docstrings aligned with behavior changes (update docstring in the same change as code).

When a docstring may be omitted:
- Very small private helpers with obvious behavior and self-explanatory naming.
- Generated or framework boilerplate where added prose would not improve understanding.

Review gate:
- A feature is not done if newly added/changed public Python APIs lack appropriate docstrings.
- Docstrings are part of executable documentation quality and reviewed with tests.

**See [STYLE_GUIDE.md](STYLE_GUIDE.md) for comprehensive guidelines on:**
- Type hints & Optional types
- Code formatting with ruff
- Type checking with mypy
- Pre-commit checklist
- Common patterns & examples

**TL;DR**: All code must pass `ruff format`, `ruff check`, and `mypy --strict` before commit.

---

## Session Notes Management

### Purpose
Keep historical records of session work, decisions, and learnings separate from the user's personal notes.

### Directory Structure
```
notes/
├── user/
│   └── NOTES.md              # Personal notes (off-limits for agents)
└── sessions/
    ├── SESSION_7_NOTES.md    # Archive of Session 7 work
    ├── SESSION_8_NOTES.md    # Current session work
    └── ...                   # Future sessions
```

### Guidelines for Agents

1. **Never modify** `notes/user/NOTES.md` — this is the user's personal space
2. **Create session files** when significant work is completed:
   - Naming: `SESSION_<N>_NOTES.md` (where N = session number)
   - Location: `notes/sessions/`
   - Content: Summary of work done, decisions made, blockers resolved

3. **Session file content should include**:
   - **Summary**: One-line description of session work
   - **Work completed**: Bullet list of tasks finished
   - **Decisions made**: Key architectural/design choices
   - **Blockers resolved**: Problems encountered & solutions
   - **Status**: Current state of project (tests passing, etc.)
   - **Next steps**: Recommendations for upcoming work

4. **Format**:
   ```markdown
   # Session N — Title (YYYY-MM-DD)
   
   **Summary**: One-liner
   
   ## Work Completed
   - ✅ Task 1
   - ✅ Task 2
   
   ## Decisions Made
   | Decision | Rationale |
   |----------|-----------|
   | ... | ... |
   
   ## Blockers & Solutions
   - Issue X: Solution Y
   
   ## Project Status
   - Tests: NNN/NNN ✅
   - Coverage: XX%
   - Type safety: mypy --strict ✅
   
   ## Next Steps
   1. ...
   2. ...
   ```

5. **Archive strategy**:
   - Keep `SESSION_N_NOTES.md` files as-is
   - Reference in sessions to build historical context
   - Use `notes/sessions/` as read-only archive for future reference

### User Notes
The `notes/user/NOTES.md` file is **reserved for the user** and should contain:
- Personal thoughts, decisions, questions
- Project-specific context (business constraints, etc.)
- Private observations about implementation
- Links to external resources or references

**Agents must never edit this file** — only create/update session notes.

