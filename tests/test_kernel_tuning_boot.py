"""Exercise boot parameter replacement and C6 verification on the controller."""

from base64 import b64encode
from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template


ROLE = Path(__file__).resolve().parents[1] / "roles/kernel_tuning"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text())


def test_uefi_replaces_only_managed_arguments_and_preserves_the_boot_device():
    boot = next(task["block"] for task in TASKS if "boot_params" in task.get("tags", []))
    variables = yaml.safe_load((ROLE / "defaults/main.yml").read_text())
    variables.update(kernel_tuning_disable_smt=True, kernel_tuning_boot_status={"stdout": "", "rc": 0})
    original = b"root=fixture ro quiet tsc=old processor.max_cstate=2 processorXmax_cstate=3 nosmt"
    variables["kernel_tuning_current_cmdline"] = {"content": b64encode(original).decode()}
    variables["kernel_tuning_cmdline_stat"] = {"stat": {"exists": True}}
    uefi = next(task["block"] for task in boot if task.get("when") == "kernel_tuning_boot_method == 'uefi'")
    for task in boot + uefi:
        if "ansible.builtin.set_fact" not in task:
            continue
        templar = Templar(loader=DataLoader(), variables=variables)
        if "when" in task and not templar.evaluate_conditional(trust_as_template(task["when"])):
            continue
        for key, value in task["ansible.builtin.set_fact"].items():
            variables[key] = templar.template(trust_as_template(value)) if isinstance(value, str) else value
    assert variables["kernel_tuning_new_cmdline"].split() == [
        "root=fixture", "ro", "quiet", "processorXmax_cstate=3", "nmi_watchdog=1", "softlockup_panic=1",
        "hung_task_panic=1", "mce=3", "edac_report=1", "nosmt",
    ]
    write = next(task for task in uefi if "ansible.builtin.copy" in task)
    assert write["ansible.builtin.copy"]["backup"] is True
    variables["kernel_tuning_cmdline_stat"] = {"stat": {"exists": False}}
    assert not Templar(loader=DataLoader(), variables=variables).evaluate_conditional(trust_as_template(write["when"]))


@pytest.mark.parametrize("rc, output, failed", [(0, "0x10\n", False), (0, "100000000", True), (1, "", True), (0, "?", True)])
def test_c6_readback_fails_closed(rc, output, failed):
    mitigation = next(task["block"] for task in TASKS if "rescue" in task)
    probe = next(task for task in mitigation if task.get("register") == "kernel_tuning_pkg_c6")
    variables = {"kernel_tuning_pkg_c6": {"rc": rc, "stdout": output}}
    templar = Templar(loader=DataLoader(), variables=variables)
    assert templar.evaluate_conditional(trust_as_template(probe["failed_when"])) == failed
