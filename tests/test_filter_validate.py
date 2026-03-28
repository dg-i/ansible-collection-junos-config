"""Tests for the validate Ansible filter."""

import pytest
from ansible.errors import AnsibleFilterError

from ansible_collections.dgi.junos_config.plugins.filter.junos_config import validate


def test_validate_returns_true_for_valid_config(sample_config):
    """validate() returns True for valid configuration data."""
    result = validate(sample_config)
    assert result is True


def test_validate_returns_true_for_empty_config():
    """validate() returns True for an empty config dict."""
    result = validate({})
    assert result is True


def test_validate_returns_result_dict_for_invalid_config(interfaces_config):
    """validate() returns a result dict when validation finds errors."""
    # The dict-style interface fixture triggers schema validation errors
    result = validate(interfaces_config)
    assert isinstance(result, dict)
    assert result["valid"] is False
    assert len(result["errors"]) > 0


def test_validate_strict_raises_on_invalid_field():
    """validate(strict=True) raises AnsibleFilterError on invalid fields."""
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    with pytest.raises(AnsibleFilterError, match="bogus-auth"):
        validate(data, strict=True)


def test_validate_strict_error_includes_field_path():
    """validate(strict=True) error includes the dotted field path."""
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    with pytest.raises(AnsibleFilterError, match="system.authentication-order"):
        validate(data, strict=True)


def test_validate_default_returns_true_for_schema_valid_config():
    """validate() returns True for config that passes schema validation.

    Note: field-level value errors (e.g. bogus enum values) are only
    caught in strict mode via convert_config. The non-strict path uses
    validate_config which does schema-level checks only.
    """
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    result = validate(data)
    assert result is True


def test_validate_returns_dict_with_errors_for_invalid_schema():
    """validate() returns a dict with valid/errors/warnings for schema errors."""
    # Use a structure that triggers schema-level validation errors
    data = {
        "interfaces": {
            "interface": {
                "xe-0/0/0": {"description": "test"},
            },
        },
    }
    result = validate(data)
    assert isinstance(result, dict)
    assert "valid" in result
    assert "errors" in result
    assert "warnings" in result


def test_validate_handles_non_native_dict_types(sample_config):
    """validate() handles dict subclasses (e.g. Ansible lazy objects)."""

    class LazyDict(dict):
        """Simulates Ansible's AnsibleMapping."""

    class LazyStr(str):
        """Simulates Ansible's AnsibleUnicode."""

    def make_lazy(obj):
        if isinstance(obj, dict):
            return LazyDict({LazyStr(k): make_lazy(v) for k, v in obj.items()})
        if isinstance(obj, list):
            return [make_lazy(item) for item in obj]
        if isinstance(obj, str):
            return LazyStr(obj)
        return obj

    lazy_data = make_lazy(sample_config)
    result = validate(lazy_data)
    assert result is True
