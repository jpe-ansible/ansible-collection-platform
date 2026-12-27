"""Evaluate the real retirement guards without issuing device commands."""

from pathlib import Path
import re

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template


ROLE = Path(__file__).resolve().parents[1] / "roles/swap"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text())
RETIRE = TASKS[-1]
STEPS = RETIRE["block"]
ZRAM = "/dev/zram0 partition"
NAME = "fixture/legacy.swap"
LINK = "/dev/zvol/" + NAME
NODE = "/dev/zd3"


def evaluate(checks, **variables):
    values = {key: trust_as_template(value) for key, value in RETIRE["vars"].items()}
    templar = Templar(loader=DataLoader(), variables=values | variables)
    return all(templar.evaluate_conditional(trust_as_template(check)) for check in checks)


def test_retirement_requires_opt_in_and_active_zram():
    defaults = yaml.safe_load((ROLE / "defaults/main.yml").read_text())
    assert not evaluate([RETIRE["when"]], **defaults)
    assert evaluate([RETIRE["when"]], swap_legacy_zvol_name=NAME)
    check = TASKS[-2]["ansible.builtin.assert"]["that"]
    assert TASKS[-2]["when"] == "not ansible_check_mode"
    assert not evaluate(check, swap_active_devices={"stdout_lines": [NODE + " partition"]})
    assert evaluate(check, swap_active_devices={"stdout_lines": [ZRAM]})


def test_only_the_legacy_fstab_record_matches():
    fstab = STEPS[-4]["ansible.builtin.lineinfile"]
    templar = Templar(loader=DataLoader(), variables={"swap_legacy_device": LINK})
    pattern = templar.template(trust_as_template(fstab["regexp"]))
    assert re.search(pattern, LINK + " none swap sw 0 0")
    assert not re.search(pattern, LINK + " none swap defaults 0 0")
    assert not re.search(pattern, LINK.replace(".", "X") + " none swap sw 0 0")


@pytest.mark.parametrize("name", [NAME, "fixture/../other", "-r", "fixture/disk@snapshot", "/dev/zd3"])
def test_retirement_takes_only_a_dataset_name(name):
    assert evaluate(STEPS[0]["ansible.builtin.assert"]["that"], swap_legacy_zvol_name=name) == (name == NAME)


@pytest.mark.parametrize("device, fmt", [(NODE, "swap"), ("", "swap"), (NODE, "ext4")])
def test_unresolved_or_non_swap_volume_is_refused(device, fmt):
    checks = STEPS[4]["ansible.builtin.assert"]["that"]
    assert evaluate(
        checks, swap_legacy_zvol_name=NAME, swap_legacy_zvol={"stdout": NAME},
        swap_legacy_zvol_node={"stdout": device}, swap_legacy_format={"stdout": fmt},
    ) == (device == NODE and fmt == "swap")


@pytest.mark.parametrize(
    "devices, safe",
    [
        ([ZRAM], True),
        ([], False),
        ([ZRAM, LINK + " partition"], False),
        ([ZRAM, NODE + " partition"], False),
        ([ZRAM, "/dev/zd30 partition", "/dev/zvol/fixture/legacyXswap partition"], True),
    ],
)
def test_retirement_rechecks_both_device_names_and_zram(devices, safe):
    swapoff, fstab, readback, guard, destroy = STEPS[-5:]
    values = dict(
        swap_legacy_zvol_name=NAME,
        swap_legacy_zvol_node={"stdout": NODE},
        swap_legacy_zvol={"rc": 0},
        ansible_check_mode=False,
        swap_active_devices={"stdout_lines": devices},
        swap_active_after_retire={"stdout_lines": devices},
    )
    assert swapoff["ansible.builtin.command"]["argv"][0] == "swapoff"
    assert evaluate(swapoff["when"], **values) == (bool(devices) and not safe)
    assert fstab["ansible.builtin.lineinfile"]["state"] == "absent"
    assert readback["register"] == "swap_active_after_retire"
    assert evaluate(guard["when"], **values)
    assert evaluate(guard["ansible.builtin.assert"]["that"], **values) == safe
    assert destroy["ansible.builtin.command"]["argv"] == ["zfs", "destroy", "-r", "{{ swap_legacy_zvol_name }}"]
    for task in (swapoff, destroy):
        assert not evaluate(task["when"], **(values | {"ansible_check_mode": True}))
        assert not evaluate(task["when"], **(values | {"swap_legacy_zvol": {"rc": 1}}))
