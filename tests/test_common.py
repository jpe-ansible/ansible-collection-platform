"""Exercise common package, relay and download guards without installing anything."""

from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template


ROLE = Path(__file__).resolve().parents[1] / "roles/common"
DEFAULTS = yaml.safe_load((ROLE / "defaults/main.yml").read_text())
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text())


def test_resolver_uses_the_gathered_gateway_and_caller_domain():
    resolver = next(task for task in TASKS if "dns" in task["tags"])
    templar = Templar(loader=DataLoader(), variables={"ansible_facts": {}})
    guard = trust_as_template(resolver["when"])
    assert not templar.evaluate_conditional(guard)
    templar.available_variables = {
        "ansible_facts": {"default_ipv4": {"gateway": "gateway"}},
        "common_dns_search_domain": "search-domain",
    }
    assert templar.evaluate_conditional(guard)
    content = templar.template(trust_as_template(resolver["ansible.builtin.copy"]["content"]))
    assert content.splitlines()[-2:] == ["search search-domain", "nameserver gateway"]


@pytest.mark.parametrize(
    "host, port, valid",
    [("", 25, False), ("relay\nother", 25, False), ("relay", 0, False), ("relay", 65536, False), ("relay", 25, True)],
)
def test_relay_requires_a_single_destination_and_valid_port(host, port, valid):
    relay = next(task for task in TASKS if "postfix" in task["tags"])
    templar = Templar(loader=DataLoader(), variables={
        **DEFAULTS, "common_postfix_relay_host": host, "common_postfix_relay_port": port,
    })
    assert not templar.evaluate_conditional(trust_as_template(relay["when"]))
    checks = relay["block"][0]["ansible.builtin.assert"]["that"]
    assert all(templar.evaluate_conditional(trust_as_template(check)) for check in checks) is valid


def test_sqlite_archive_is_pinned_and_only_the_requested_tool_is_installed():
    ingress = TASKS[-1]
    tasks = ingress["block"]
    variables = {key: trust_as_template(value) if isinstance(value, str) else value for key, value in DEFAULTS.items()}
    templar = Templar(loader=DataLoader(), variables=variables)
    assert not templar.evaluate_conditional(trust_as_template(ingress["when"]))
    guard = tasks[0]["ansible.builtin.assert"]["that"][0]
    for architecture, accepted in [("aarch64", False), ("x86_64", True)]:
        templar.available_variables = variables | {"ansible_facts": {"architecture": architecture}}
        assert templar.evaluate_conditional(trust_as_template(guard)) is accepted

    download = next(task["ansible.builtin.get_url"] for task in tasks if "ansible.builtin.get_url" in task)
    url = templar.template(trust_as_template(download["url"]))
    assert url == "https://www.sqlite.org/2026/sqlite-tools-linux-x64-3540100.zip"
    assert templar.template(trust_as_template(download["checksum"])) == (
        "sha256:a21062b333c7d66d7d8c42054c0fab1c1899729185289ad14bd4f25f9f576d14"
    )
    assert tasks[-2]["ansible.builtin.unarchive"]["include"] == ["sqlite3_rsync"]
    install = tasks[-1]["ansible.builtin.copy"]
    assert (install["owner"], install["group"], install["mode"]) == ("root", "root", "0755")
