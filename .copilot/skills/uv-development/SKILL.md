# SKILL: UV Development Environment

**Phase**: All phases  
**Owner**: All agents (Core Architect, Language Plugins, Graph/Export, CLI/Testing)  
**Deliverable**: Consistent development workflow using `uv` package manager  

## When to Use This Skill
- Setting up development environment
- Installing or updating dependencies
- Running tests, linting, type checks
- Troubleshooting dependency conflicts or missing packages
- Debugging import errors

## Quick Reference: uv Commands

### Environment Setup
```bash
# Initialize virtual environment and install dependencies
uv sync

# Activate virtual environment (Windows)
.venv\Scripts\Activate.ps1

# Activate virtual environment (Unix)
source .venv/bin/activate
```

### Managing Dependencies
```bash
# Add production dependency
uv add <package_name>

# Add development dependency
uv add --dev <package_name>

# Remove dependency
uv remove <package_name>

# Update lock file (after manual pyproject.toml changes)
uv lock

# List installed packages
uv pip list
```

### Running Code
```bash
# Run Python script via uv (uses venv automatically)
uv run python script.py

# Run specific module
uv run python -m my_module

# Run Python REPL
uv run python
```

### Testing & Code Quality
```bash
# Run all tests with verbose output
uv run pytest tests/ -v

# Run specific test file
uv run pytest tests/test_models.py -v

# Run tests with coverage report
uv run pytest tests/ --cov=core --cov=languages --cov-report=term-missing

# Run type checker (mypy)
uv run mypy core/ languages/ graph/ export/

# Check code style (ruff)
uv run ruff check .

# Format code (ruff)
uv run ruff format .

# Run all checks (format + lint + type)
uv run ruff format . && uv run ruff check . && uv run mypy core/
```

## Common Workflows

### Starting a Development Session
```bash
# 1. Activate virtual environment
cd c:\Users\cvaudry\Documents\Pro\Workspace\cvaudry\codebase-analyzer
.venv\Scripts\Activate.ps1

# 2. Install/sync dependencies
uv sync

# 3. Run tests to verify setup
uv run pytest tests/ -v

# 4. Start coding!
```

### Adding a New Dependency
```bash
# For production code (Tree-Sitter, Pydantic, etc.)
uv add package_name

# For testing/development only (pytest, mypy, ruff, etc.)
uv add --dev package_name

# This updates pyproject.toml AND uv.lock automatically
# Always commit uv.lock to version control!
```

### Before Committing Changes
```bash
# Format code
uv run ruff format .

# Check for style/lint issues
uv run ruff check . --fix

# Type checking
uv run mypy core/ languages/

# Run full test suite
uv run pytest tests/ -v

# If all pass, commit (including uv.lock!)
```

### Debugging Import Errors
```bash
# Verify Python path
uv run python -c "import sys; print(sys.path)"

# Check installed packages
uv pip list | grep <package_name>

# Reinstall dependencies (clean sync)
uv sync --refresh

# Clear cache and resync
rm -r .venv
uv sync
```

## Key Differences from pip

| Task | `pip` | `uv` |
|------|-------|-----|
| Install deps | `pip install -e .` | `uv sync` |
| Add package | `pip install X` | `uv add X` |
| Dev deps | `pip install -e .[dev]` | `uv sync` (automatic) |
| Lock file | Manual (`pip freeze`) | Automatic (`uv.lock`) |
| Speed | Slower | **Much faster** |
| Lock determinism | Poor | **Excellent** |

## Important Notes

1. **Never modify `pyproject.toml` manually** — use `uv add/remove` instead
2. **Always commit `uv.lock`** — it ensures reproducible builds
3. **Use `uv sync`** not `pip install` — respects lock file
4. **Virtual environment is automatic** — `uv` manages `.venv/` internally
5. **All test/lint commands use `uv run`** — ensures venv activation

## Troubleshooting

### Issue: "Python not found"
```bash
# Solution: Make sure venv is activated
.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate   # Unix
```

### Issue: "Module not found" after adding dependency
```bash
# Solution: Resync dependencies
uv sync

# Or clear and reinstall
rm -r .venv && uv sync
```

### Issue: `uv.lock` conflicts in git
```bash
# Solution: Re-generate lock file and commit
uv lock
git add uv.lock
git commit -m "Update dependencies"
```

### Issue: "Permission denied" on `.venv/Scripts/Activate.ps1`
```bash
# Solution: Set execution policy (Windows PowerShell)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or run command directly
powershell -ExecutionPolicy RemoteSigned -File ".venv\Scripts\Activate.ps1"
```

## References
- [uv Documentation](https://docs.astral.sh/uv/)
- [pyproject.toml (this project)](../pyproject.toml)
- [AGENTS.md](../AGENTS.md) — development environment section
- [.agent.md](../.agent.md) — tool restrictions and conventions
