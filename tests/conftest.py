"""Shared fixtures for Ansible filter plugin tests."""

import sys
from pathlib import Path

import pytest

# Ensure ansible_collections.dgi.junos_config resolves when running
# tests directly (outside Ansible).
_collection_root = Path(__file__).resolve().parent.parent
_namespace_root = str(_collection_root)
if _namespace_root not in sys.path:
    sys.path.insert(0, _namespace_root)


@pytest.fixture
def sample_config():
    """Minimal Junos config dict for testing."""
    return {
        "system": {
            "host-name": "router1",
        },
    }


@pytest.fixture
def interfaces_config():
    """Interface config dict exercising common node types."""
    return {
        "interfaces": {
            "interface": {
                "xe-0/0/0": {
                    "description": "Uplink to spine",
                    "mtu": "9192",
                    "unit": {
                        "0": {
                            "family": {
                                "inet": {
                                    "address": {
                                        "10.0.0.1/30": None,
                                    },
                                },
                            },
                        },
                    },
                },
            },
        },
    }
