"""Check both the persistence directory and the readback of each sysctl."""

from base64 import b64encode
from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template


ROLE = Path(__file__).resolve().parents[1] / "roles/crash_diagnostics"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text())
DEFAULTS = yaml.safe_load((ROLE / "defaults/main.yml").read_text())


@pytest.mark.parametrize(
    "path, content, valid",
    [
        (DEFAULTS["crash_diagnostics_sysctl_file"], "vm.panic_on_oom=0\nkernel.panic = 10\n", True),
        ("/etc/sysctl.conf", "kernel.panic = 10", False),
        (DEFAULTS["crash_diagnostics_sysctl_file"], "# kernel.panic=10\nkernelXpanic=10\n", False),
    ],
)
def test_panic_policy_must_reach_a_persistent_sysctl_file(path, content, valid):
    variables = {
        "crash_diagnostics_sysctl_file": path,
        "crash_diagnostics_sysctl_persisted": {"content": b64encode(content.encode()).decode()},
        "item": {"name": "kernel.panic"},
    }
    templar = Templar(loader=DataLoader(), variables=variables)
    checks = [
        check
        for task in TASKS if "sysctl" in task.get("tags", []) and "ansible.builtin.assert" in task
        for check in task["ansible.builtin.assert"]["that"]
    ]
    assert all(templar.evaluate_conditional(trust_as_template(check)) for check in checks) == valid
