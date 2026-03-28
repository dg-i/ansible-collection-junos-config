# Project Instructions for Claude

## Documentation

Always update **README.md** and **REQUIREMENTS.MD** when making changes
to functionality, CLI commands, architecture, or verification steps.

## Git Workflow

- Create git commits for changes, but **never push** (we run in an
  isolated Docker container without remote access).
- **Before every commit**, bump the patch version in `galaxy.yml`
  (e.g. `1.0.0` → `1.0.1` → `1.0.2`). This keeps every commit
  uniquely versioned.
- **After every commit**, create a git tag matching the version in
  `galaxy.yml` (e.g. `git tag v1.0.55`). This ensures every commit
  is tagged with its version for easy reference.

## Environment

This project runs in an isolated Docker container. Be permissive with
commands — there are no production systems or shared state at risk.

## Python Tooling

- **Python**: `/home/claude/.claudebox/.venv/bin/python` (3.14, activated in PATH)
- **Package manager**: `uv` (not pip). Install packages with:
  ```bash
  uv pip install <package>
  ```
- **Lock file**: `uv.lock` — run `uv sync` after changing `pyproject.toml`
- **Dev dependencies**: install all with `uv pip install -e '.[dev]'`

## Running Tests

```bash
python -m pytest tests/ -v
```

Test files live in `tests/` and use fixtures from `tests/conftest.py`.

## Project Layout

- `plugins/filter/junos_config.py` — Ansible filter plugin (wraps junoscfg)
- `plugins/module_utils/__init__.py` — Package marker
- `tests/` — pytest test suite
- `examples/` — example YAML/JSON files
- `ansible_collections/dgi/junos_config` — symlink to `../../` (enables imports)

## Key Architecture

This collection is a thin Ansible filter plugin layer over
[junoscfg](https://pypi.org/project/junoscfg/).

Four filters:
- `render` → structured (curly-brace) output via `junoscfg.convert_config()`
- `render_json` → JSON output via `junoscfg.convert_config()`
- `render_set` → set-command output via `junoscfg.convert_config()`
- `validate` → schema validation via `junoscfg.validate_config()`

YAML keys use hyphens (matching Junos keywords directly).
Whole-config model only. Structured (curly-brace) output only.
