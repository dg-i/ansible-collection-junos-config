# dgi.junos_config

An Ansible Collection for Junos configuration generation, powered by
[junoscfg](https://pypi.org/project/junoscfg/).

Define your Junos configuration in YAML and render it to
production-ready structured (curly-brace) Junos config — validated
against the Juniper schema, so typos and invalid knobs are caught
before they reach your devices.

## What You Get

- **Write YAML, get Junos config.** No hand-crafted Jinja2 templates.
  Filter plugins handle all config sections — output as structured,
  JSON, or set commands.
- **Schema validation.** Your YAML is checked against the Junos schema.
  Invalid keys, wrong types, and missing fields are flagged immediately.
  Use the `validate` filter for pre-flight checks.
- **Ansible-native.** Install the collection once and use filter plugins
  from any playbook — no role dependency required.

```
YAML data  ──→  render       ──→  Junos structured config
           ──→  render_json  ──→  Junos JSON config
           ──→  render_set   ──→  Junos set commands
           ──→  validate     ──→  schema validation result
```

## Installation

Requires Python 3.10+ and Ansible 2.14+.

### Install from Git (one-off)

```bash
ansible-galaxy collection install git@github.com:dg-i/ansible-collection-junos-config.git
```

### Using requirements.yml (recommended)

For reproducible project setups, add the collection to your Ansible
project's `requirements.yml`:

```yaml
---
collections:
  - name: git@github.com:dg-i/ansible-collection-junos-config.git
    type: git
```

Then install all collections at once:

```bash
ansible-galaxy collection install -r requirements.yml
```

#### Pinning a specific version

Each release is tagged in git (e.g. `v1.0.67`). Pin to a version to
avoid surprises:

```yaml
---
collections:
  - name: git@github.com:dg-i/ansible-collection-junos-config.git
    type: git
    version: v1.0.67
```

#### Updating to the latest version

To pull the latest version from git, run with `--force` (this
re-downloads even if a version is already installed):

```bash
ansible-galaxy collection install -r requirements.yml --force
```

If you had a pinned version, update the `version:` field in
`requirements.yml` to the desired tag first, then re-run the command
above.

To remove the version pin and always track the latest commit, simply
omit the `version:` line from `requirements.yml`.

### Python dependencies

The collection depends on `junoscfg`, which must be installed in
the Python environment used by Ansible:

```bash
pip install junoscfg
```

This pulls all required transitive dependencies (pyyaml, jsonschema,
click, lark).

## Filter Plugins

Use the collection's filter plugins directly from any playbook.

### Available Filters

| Filter | Signature | Description |
|--------|-----------|-------------|
| `render` | `data \| render(path?, relative?, strict?)` | Render whole-config YAML dict to structured (curly-brace) Junos config |
| `render_json` | `data \| render_json(path?, relative?, strict?)` | Render whole-config YAML dict to Junos JSON config |
| `render_set` | `data \| render_set(path?, relative?, strict?)` | Render whole-config YAML dict to Junos set commands |
| `validate` | `data \| validate(strict?)` | Validate YAML config against the Juniper schema |

### Parameters (render, render_json, render_set)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `path` | string | `None` | Dot-separated config path to filter output (e.g. `"interfaces"`, `"protocols.bgp"`) |
| `relative` | bool | `False` | Strip the path prefix from output. Requires `path`. |
| `strict` | bool | `False` | Fail with an error on field validation problems instead of silently continuing. |

### Parameters (validate)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `strict` | bool | `False` | When `True`, raises an error on validation failures. When `False`, returns `True` for valid config or a dict with `valid`, `errors`, and `warnings` keys. |

### Usage Examples

#### Render Configuration

```yaml
- name: Render full Junos config
  ansible.builtin.set_fact:
    junos_config: >-
      {{ junos_data | dgi.junos_config.render }}
```

#### Render a Single Section

```yaml
- name: Render only the interfaces section
  ansible.builtin.set_fact:
    iface_config: >-
      {{ junos_data | dgi.junos_config.render(path="interfaces") }}
```

This produces only the `interfaces { ... }` block from the full config.

#### Render a Section Without the Wrapper

```yaml
- name: Render BGP config relative to its path
  ansible.builtin.set_fact:
    bgp_config: >-
      {{ junos_data | dgi.junos_config.render(path="protocols.bgp", relative=True) }}
```

With `relative=True` the `protocols { bgp { ... } }` wrapper is
stripped — the output starts directly at the matched subtree.

#### Render as JSON

```yaml
- name: Render Junos JSON config (for load override json)
  ansible.builtin.set_fact:
    junos_json: >-
      {{ junos_data | dgi.junos_config.render_json }}
```

#### Render as Set Commands

```yaml
- name: Render Junos set commands
  ansible.builtin.set_fact:
    junos_set: >-
      {{ junos_data | dgi.junos_config.render_set }}
```

#### Validate Before Rendering

```yaml
- name: Validate config before applying
  ansible.builtin.assert:
    that:
      - junos_data | dgi.junos_config.validate is true
    fail_msg: "Junos config validation failed"

- name: Validate with strict mode (fails on field-level errors)
  ansible.builtin.set_fact:
    valid: >-
      {{ junos_data | dgi.junos_config.validate(strict=True) }}
```

#### Strict Validation

```yaml
- name: Render config and fail on invalid fields
  ansible.builtin.set_fact:
    junos_config: >-
      {{ junos_data | dgi.junos_config.render(strict=True) }}
```

With `strict=True` the filter fails immediately when the YAML contains
invalid field values (wrong enum choices, bad IP addresses, out-of-range
integers, etc.). The error message includes the dotted field path and
what was expected, so you can pinpoint the problem quickly.

## Example Playbook

A complete runnable example lives in
[`examples/playbook/`](examples/playbook/). See its
[README](examples/playbook/README.md) for setup and usage.

Quick start:

```bash
cd examples/playbook
uv sync
uv run ansible-playbook -i inventory.ini site.yml
```

## YAML Format

junoscfg uses a flat YAML format where each key is a
space-separated configuration path (matching Junos `set` commands)
mapped to `true`. Use `junoscfg convert -i conf -e yaml` to generate
YAML from any structured config.

- **Hyphen keywords** — `host-name`, `vlan-id`, `aggregated-ether-options`
  (matching Junos keywords directly).
- **Whole-config model** — the YAML sits under a top-level
  `configuration:` key.
- **Presence flags** — leaf keywords with no value map to `true`.

### What Your YAML Looks Like

```yaml
configuration:
  interfaces:
    interface:
    - name: xe-0/0/0
      description: Uplink to spine
      mtu: '9192'
      unit:
      - name: '0'
        family:
          inet:
            address:
            - name: 10.0.0.1/30
    - name: ae0
      description: LACP bundle
      aggregated-ether-options:
        minimum-links: '1'
        lacp:
          active:
          - null
          periodic: fast
```

### What Comes Out

```junos
interfaces {
    xe-0/0/0 {
        description "Uplink to spine";
        mtu 9192;
        unit 0 {
            family inet {
                address 10.0.0.1/30;
            }
        }
    }
    ae0 {
        description "LACP bundle";
        aggregated-ether-options {
            minimum-links 1;
            lacp {
                active;
                periodic fast;
            }
        }
    }
}
```

### Reserved Key Prefixes

Keys starting with `_ansible` or `_meta_` are automatically stripped
before processing. They never appear in the rendered Junos config:

```yaml
configuration:
  protocols:
    bgp:
      group:
      - name: PEERS
        neighbor:
        - name: 10.0.0.1
          _ansible_host spine01: true    # stripped before rendering
          description: Spine 01
          peer-as: '65001'
```

## CLI

junoscfg provides its own CLI for quick testing:

```bash
# Install the CLI
pip install junoscfg

# Convert structured config to YAML
junoscfg convert -i conf -e yaml config.conf

# Convert YAML to structured config
junoscfg convert -i yaml -e conf config.yaml

# Validate YAML config
junoscfg convert -i yaml -v config.yaml
```

See the [junoscfg documentation](https://pypi.org/project/junoscfg/)
for full CLI usage.

## Running Tests

```bash
pip install -e '.[dev]'
pytest tests/ -v
```

## Technical Details

For architecture and dependency information see
[REQUIREMENTS.MD](REQUIREMENTS.MD).
