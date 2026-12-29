"""Render chrony source selection with the role's real defaults."""

from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/ntp"


@pytest.mark.parametrize(
    "options, gateway, expected",
    [
        ({}, "gateway", ["pool fallback"]),
        ({"ntp_servers": ["source"]}, "gateway", ["server source"]),
        ({"ntp_prefer_gateway": True}, None, ["pool fallback"]),
        ({"ntp_prefer_gateway": True}, "gateway", ["server gateway iburst prefer", "pool fallback"]),
        (
            {"ntp_servers": ["source"], "ntp_fallback_pools": True},
            "gateway",
            ["server source", "pool fallback"],
        ),
        (
            {"ntp_servers": ["source"], "ntp_prefer_gateway": True, "ntp_fallback_pools": True},
            "gateway",
            ["server gateway iburst prefer", "server source", "pool fallback"],
        ),
    ],
)
def test_chrony_sources(options, gateway, expected):
    variables = yaml.safe_load((ROLE / "defaults/main.yml").read_text())
    variables.update(
        ntp_pools=["fallback"],
        ansible_managed="fixture",
        ansible_facts={"default_ipv4": {"gateway": gateway}} if gateway else {},
        **options,
    )
    template = (ROLE / "templates/chrony.conf.j2").read_text()
    rendered = Templar(loader=DataLoader(), variables=variables).template(trust_as_template(template))
    assert [line for line in rendered.splitlines() if line.startswith(("server ", "pool "))] == expected


@pytest.mark.parametrize("serve, cidrs, accepted", [
    (False, [], True), (True, ["192.0.2.0/24"], True), (True, [], False),
])
def test_a_time_server_names_its_clients(serve, cidrs, accepted):
    tasks = yaml.safe_load((ROLE / "tasks/main.yml").read_text())
    checks = tasks[0]["ansible.builtin.assert"]["that"]
    assert evaluate(checks, ntp_serve=serve, ntp_allow_cidrs=cidrs) == accepted
