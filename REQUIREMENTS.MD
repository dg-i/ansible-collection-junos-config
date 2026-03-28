# dgi.junos_config — Requirements and Technical Specification

## 1. Overview

An Ansible Collection that provides Junos configuration generation
powered by [junoscfg](https://pypi.org/project/junoscfg/).

The collection is a thin Ansible filter plugin layer that delegates
config rendering to junoscfg.

---

## 2. Architecture

```
YAML dict (from Ansible)
    ↓  yaml.dump()
YAML string
    ├─→  junoscfg.convert_config(to_format=STRUCTURED)  →  curly-brace config
    ├─→  junoscfg.convert_config(to_format=JSON)         →  JSON config
    ├─→  junoscfg.convert_config(to_format=SET)          →  set commands
    └─→  junoscfg.validate_config()                      →  validation result
```

---

## 3. Design Decisions

| Decision | Rationale |
|----------|-----------|
| Whole-config model only | junoscfg operates on full configuration trees |
| Multiple output formats | Structured, JSON, and set commands cover all Junos loading methods |
| Hyphen keys natively | No underscore→hyphen conversion needed; matches Junos |
| junoscfg as sole dependency | Consolidates rendering in one package |
| No bundled schemata | junoscfg bundles its own schema artifacts |
| No CLI | junoscfg provides its own `junoscfg` CLI |
| `_ansible`/`_meta_` stripping | Handled natively by junoscfg's YAML converter |

---

## 4. Filter Plugin API

### 4.1 `render(data, path=None, relative=False, strict=False)`

Renders a YAML config dict to structured (curly-brace) Junos configuration.

- **Input**: Python dict representing the whole config (under `configuration` key)
- **Output**: String of structured (curly-brace) Junos config
- **path**: Dot-separated config path (e.g. `"interfaces"`, `"protocols.bgp"`) to filter output to a subtree
- **relative**: If `True`, strip the path prefix from output. Requires `path`.
- **strict**: If `True`, raise `AnsibleFilterError` on field validation errors
- **Raises**: `ValueError` if `relative=True` without `path`; `AnsibleFilterError` if `strict=True` and validation errors are found
- **Delegates to**: `junoscfg.convert_config(to_format=STRUCTURED, ...)`

### 4.2 `render_json(data, path=None, relative=False, strict=False)`

Renders a YAML config dict to Junos JSON configuration (for `load override json`).

- **Input/Output**: Same as `render`, but outputs JSON string
- **Parameters**: Same as `render`
- **Delegates to**: `junoscfg.convert_config(to_format=JSON, ...)`

### 4.3 `render_set(data, path=None, relative=False, strict=False)`

Renders a YAML config dict to Junos set commands.

- **Input/Output**: Same as `render`, but outputs set-command string
- **Parameters**: Same as `render`
- **Delegates to**: `junoscfg.convert_config(to_format=SET, ...)`

### 4.4 `validate(data, strict=False)`

Validates YAML configuration data against the Juniper schema.

- **Input**: Python dict representing the whole config
- **Output**: `True` if valid; otherwise a dict with `valid`, `errors`, and `warnings` keys
- **strict**: If `True`, raise `AnsibleFilterError` on validation errors instead of returning a result
- **Delegates to**: `junoscfg.validate_config()` (non-strict) or `junoscfg.convert_config(strict=True)` (strict mode)

---

## 5. Dependencies

| Package | Purpose | Required For |
|---------|---------|--------------|
| Python 3.10+ | Runtime | All |
| `junoscfg>=0.5.8` | Rendering & validation | All filters |
| `pytest` | Testing | `tests/` |
| `ansible-core` | Automation | Collection usage |

junoscfg transitively provides: `pyyaml`, `jsonschema`, `click`,
`lark`.

---

## 6. Project Structure

```
dgi.junos_config/
├── galaxy.yml                          # Collection metadata
├── plugins/
│   ├── filter/
│   │   └── junos_config.py           # Ansible filter plugin (4 filters)
│   └── module_utils/
│       └── __init__.py                 # Package marker
├── tests/
│   ├── conftest.py                     # Shared fixtures
│   ├── test_filter_render.py           # render filter tests
│   ├── test_filter_render_json.py     # render_json filter tests
│   ├── test_filter_render_set.py      # render_set filter tests
│   └── test_filter_validate.py        # validate filter tests
├── examples/                           # Example configs and playbook
│   └── playbook/                      # Runnable Ansible playbook (see its README)
├── ansible_collections/dgi/junos_config → ../../  # Import symlink
├── pyproject.toml                      # Package metadata
├── README.md                           # User documentation
└── REQUIREMENTS.MD                     # This file
```

---

## 7. Verification Checklist

1. `pip install -e '.[dev]'` — installs with junoscfg
2. `pytest tests/ -v` — all tests pass
3. Filter plugin: `render` produces structured config from YAML dict
4. Filter plugin: `render_json` produces JSON config from YAML dict
5. Filter plugin: `render_set` produces set commands from YAML dict
6. Filter plugin: `validate` validates YAML config against schema
7. `_ansible`/`_meta_` keys are stripped before rendering
