"""Ansible filter plugin for Junos configuration generation.

Registers the ``render`` filter, delegating to junoscfg.
"""

import json

import yaml
from ansible.errors import AnsibleFilterError

from junoscfg import FieldValidationError, Format, convert_config, validate_config


def render(data, path=None, relative=False, strict=False):
    """Render YAML data to structured (curly-brace) Junos configuration.

    Args:
        data: Configuration dict (whole-config, hyphen keys).
        path: Dot-separated config path to filter output
            (e.g. ``"interfaces"`` or ``"protocols.bgp"``).
        relative: If ``True``, strip the *path* prefix from the output
            so the result starts at the matched level. Requires *path*.
        strict: If ``True``, raise on field validation errors instead
            of silently continuing.

    Returns:
        Junos structured configuration string.

    Raises:
        AnsibleFilterError: When *strict* is True and validation errors
            are found in the configuration data.
    """
    return _convert(data, Format.STRUCTURED, path=path, relative=relative, strict=strict)


def _convert(data, to_format, path=None, relative=False, strict=False):
    """Shared conversion logic for all render filters."""
    native_data = json.loads(json.dumps(data))
    yaml_str = yaml.dump({"configuration": native_data}, default_flow_style=False, allow_unicode=True)
    try:
        return convert_config(
            yaml_str,
            from_format=Format.YAML,
            to_format=to_format,
            path=path,
            relative=relative,
            strict=strict,
        )
    except FieldValidationError as exc:
        details = "; ".join(
            f"{e.path}: {e.message}" for e in exc.result.errors
        )
        raise AnsibleFilterError(
            f"render strict: {len(exc.result.errors)} validation error(s): {details}"
        ) from exc


def render_json(data, path=None, relative=False, strict=False):
    """Render YAML data to Junos JSON configuration.

    Args:
        data: Configuration dict (whole-config, hyphen keys).
        path: Dot-separated config path to filter output.
        relative: If ``True``, strip the *path* prefix from output.
        strict: If ``True``, raise on field validation errors.

    Returns:
        Junos JSON configuration string.

    Raises:
        AnsibleFilterError: When *strict* is True and validation errors
            are found.
    """
    return _convert(data, Format.JSON, path=path, relative=relative, strict=strict)


def render_set(data, path=None, relative=False, strict=False):
    """Render YAML data to Junos set commands.

    Args:
        data: Configuration dict (whole-config, hyphen keys).
        path: Dot-separated config path to filter output.
        relative: If ``True``, strip the *path* prefix from output.
        strict: If ``True``, raise on field validation errors.

    Returns:
        Junos set-command configuration string.

    Raises:
        AnsibleFilterError: When *strict* is True and validation errors
            are found.
    """
    return _convert(data, Format.SET, path=path, relative=relative, strict=strict)


def validate(data, strict=False):
    """Validate YAML configuration data against the Juniper schema.

    Args:
        data: Configuration dict (whole-config, hyphen keys).
        strict: If ``True``, raise on validation errors instead of
            returning a result dict.

    Returns:
        ``True`` if the configuration is valid; otherwise a dict with
        ``valid``, ``errors``, and ``warnings`` keys.

    Raises:
        AnsibleFilterError: When *strict* is True and validation errors
            are found.
    """
    native_data = json.loads(json.dumps(data))
    yaml_str = yaml.dump({"configuration": native_data}, default_flow_style=False, allow_unicode=True)

    if strict:
        try:
            convert_config(
                yaml_str,
                from_format=Format.YAML,
                to_format=Format.STRUCTURED,
                strict=True,
            )
        except FieldValidationError as exc:
            details = "; ".join(
                f"{e.path}: {e.message}" for e in exc.result.errors
            )
            raise AnsibleFilterError(
                f"validate strict: {len(exc.result.errors)} validation error(s): "
                f"{details}"
            ) from exc
        return True

    result = validate_config(yaml_str, format="yaml")
    if result.valid:
        return True
    return {
        "valid": result.valid,
        "errors": [str(e) for e in result.errors],
        "warnings": [str(w) for w in result.warnings],
    }


class FilterModule:
    """Ansible filter plugin entry point."""

    def filters(self):
        return {
            "render": render,
            "render_json": render_json,
            "render_set": render_set,
            "validate": validate,
        }
