# Example Playbook — dgi.junos_config

A complete Ansible playbook demonstrating:

- **`junoscfg edityaml ansibilize`** workflow with group_vars / host_vars
- **BGP peer filtering** — exclude own AS from the neighbor list
- **Per-host interface merging** — append host-only interfaces via `combine(list_merge='append')`
- **`render` filter** with `path` and `relative` parameters
- **`render_json` filter** producing Junos JSON config (for `load override json`)
- **Jinja2 templates** producing per-host Junos config files in both formats

## Quick Start

### 1. Install dependencies

```bash
cd examples/playbook
uv sync
```

This installs `ansible-core`, `junoscfg`, and `netaddr` (for
`ipmath` filter support).

### 2. Run the playbook

```bash
# Structured (curly-brace) output
uv run ansible-playbook -i inventory.ini site.yml

# JSON output (for load override json)
uv run ansible-playbook -i inventory.ini site-json.yml
```

Output lands in `temp/router1.conf` / `temp/router2.conf` (structured)
or `temp/router1.json` / `temp/router2.json` (JSON).

### Without uv

If you prefer pip:

```bash
pip install ansible-core netaddr junoscfg
ansible-playbook -i inventory.ini site.yml       # structured output
ansible-playbook -i inventory.ini site-json.yml   # JSON output
```

## What It Does

The playbook generates per-host Junos configuration files:

1. **Loads shared config** from `group_vars/routers.yml` — BGP peers,
   ansibilized interfaces with `{{ variable }}` placeholders, and
   point-to-point addresses using Jinja2 arithmetic (`base + offset`)
2. **Loads global config** from `group_vars/all.yml` — personalized
   users (groups with SSH keys)
3. **Resolves host-specific values** from `host_vars/` — loopback
   addresses, AS number, ISL descriptions, and optional extra interfaces
4. **Filters BGP peers** — removes the host's own AS from the neighbor
   list using `rejectattr`, then rebuilds the config tree with `combine`
5. **Merges host-specific interfaces** — appends `interfaces_host_var`
   (if defined) into the shared config via `combine(list_merge='append')`
6. **Renders Junos config** — passes each section through
   `dgi.junos_config.render(path=..., relative=True)`

## File Structure

```
├── pyproject.toml           # uv dependencies (ansible-core + junoscfg + netaddr)
├── inventory.ini            # 2 hosts, connection: local
├── site.yml                 # Playbook → structured (curly-brace) output
├── site-json.yml            # Playbook → JSON output
├── group_vars/
│   ├── all.yml              # global_personalized_users (SSH keys)
│   └── routers.yml          # bgp_peers_cfg + interfaces_cfg (templatized)
├── host_vars/
│   ├── router1.yml          # my_as, loopbacks, ISL descriptions, extra interfaces
│   └── router2.yml          # my_as, loopbacks, ISL descriptions
└── templates/
    ├── junos.conf.j2        # Renders sections via render filter
    └── junos.json.j2        # Renders full config via render_json filter
```

## Regenerating Data

The YAML data in `group_vars/routers.yml` was generated with:

```bash
# BGP peers
junoscfg convert -e yaml examples/protocols-admsw.conf \
  | junoscfg edityaml rename-root --to bgp_peers_cfg

# Interfaces (ansibilized, -P for offset-mode addresses)
junoscfg convert -e yaml examples/interfaces-admsw.set \
  | junoscfg edityaml rename-root --to interfaces_cfg \
  | junoscfg edityaml ansibilize --root "interfaces_cfg" \
      -P "interface_addr:interfaces.interface[*].unit[*].family.*.address[*].name" \
      -p "interface_descr:interfaces.interface[*].description" \
      -p "interface_unit_descr:interfaces.interface[*].unit[*].description" \
      -p "interface_mtu:interfaces.interface[*].mtu"
```

`-P` (uppercase) generates offset-mode expressions for addresses.
`-p` (lowercase) extracts literal values as shared defaults.
