"""Evaluate the role's unit contract before any package or service changes."""

from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template


ROLE = Path(__file__).resolve().parents[1] / "roles/pve_host_systemd_units"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text())
UNIT = {"name": "example.service", "content": "[Unit]\n[Service]\nExecStart=/usr/bin/true\n"}


@pytest.mark.parametrize(
    "overrides, accepted",
    [
        ({}, True),
        ({"state": "started", "enabled": True, "python_packages": ["example"], "python_virtualenv": "/opt/venv"}, True),
        ({"name": "../outside.service"}, False),
        ({"content": "[Unit]\n[Service]\n"}, False),
        ({"content": "[Unit]\nExecStart=/usr/bin/true"}, False),
        ({"state": "restarted"}, False),
        ({"enabled": "false"}, False),
        ({"python_packages": ["example"]}, False),
        ({"python_packages": ["example"], "python_virtualenv": "relative"}, False),
        ({"python_packages": [1], "python_virtualenv": "/opt/venv"}, False),
    ],
)
def test_contract_validation(overrides, accepted):
    templar = Templar(loader=DataLoader(), variables={"item": UNIT | overrides})
    checks = TASKS[0]["ansible.builtin.assert"]["that"]
    assert all(templar.evaluate_conditional(trust_as_template(check)) for check in checks) is accepted


def test_unit_permissions_and_reload_order():
    copy, flush, service = TASKS[-3:]
    unit = copy["ansible.builtin.copy"]
    assert (unit["owner"], unit["group"], unit["mode"]) == ("root", "root", "0644")
    assert copy["notify"] == "Reload systemd unit definitions"
    assert flush["ansible.builtin.meta"] == "flush_handlers"
    assert "ansible.builtin.systemd" in service
