from pathlib import Path

import pytest
import yaml

from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template
from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/wol_enable"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


GUARDS = [t["ansible.builtin.assert"]["that"] for t in TASKS if "ansible.builtin.assert" in t]


@pytest.mark.parametrize("interface, mac, valid", [
    ("", "", False), ("eth0", "invalid", False), ("eth0", "", True), ("eth0", ":".join(["00", "00", "5e", "00", "53", "01"]), True),
])
def test_requires_an_interface_and_valid_optional_mac(interface, mac, valid):
    assert evaluate(GUARDS[0], wol_enable_interface=interface, wol_enable_mac=mac) == valid


@pytest.mark.parametrize("resolved", ["", "eth1", "eth0"])
def test_refuses_missing_and_unknown_interfaces(resolved):
    assert evaluate(GUARDS[1], wol_enable_interface_resolved=resolved, ansible_facts={"interfaces": ["eth0"]}) == (resolved == "eth0")


@pytest.mark.parametrize("modes", ["", "d", "pumbg"])
def test_requires_magic_packet_support(modes):
    assert evaluate(GUARDS[2], wol_enable_supported_modes=modes) == ("g" in modes)


def test_refuses_publication_without_an_address():
    assert not evaluate(GUARDS[3], wol_enable_mac_resolved="")


def test_reads_the_supported_modes_from_ethtool():
    fact = next(t for t in TASKS if t["name"].startswith("Extract the NIC"))["ansible.builtin.set_fact"]
    output = {"wol_enable_ethtool": {"stdout": "\tSupports Wake-on: pumbg\n\tWake-on: d\n"}}
    templar = Templar(loader=DataLoader(), variables=output)
    assert templar.template(trust_as_template(fact["wol_enable_supported_modes"])) == "pumbg"
