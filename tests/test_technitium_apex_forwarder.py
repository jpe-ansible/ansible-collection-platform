"""The parent apex domain joins the DHCP guest conditional-forwarder zones."""

from pathlib import Path

import pytest
import yaml
from ansible.template import trust_as_template

from technitium_support import _all, _find, _render

ROOT = Path(__file__).resolve().parents[1]
DNS_DEFAULTS = "roles/technitium_dns/defaults/main/02-ingress-and-apex.yml"
DNS_FORWARDERS = "roles/technitium_dns/tasks/main/dhcp_guest_forwarders.yml"


@pytest.fixture
def variables():
    defaults = yaml.safe_load((ROOT / DNS_DEFAULTS).read_text())
    variables = {
        key: trust_as_template(value) if isinstance(value, str) else value
        for key, value in defaults.items()
    }
    variables.update({
        "technitium_dns_dhcp_guest_fqdns": ["guest40.example.net"],
        "technitium_dns_apex_domain": "example.net",
        "technitium_dns_apex_forwarder_enabled": True,
    })
    return variables


@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        ({}, ["guest40.example.net", "example.net"]),
        ({"technitium_dns_apex_forwarder_enabled": False}, ["guest40.example.net"]),
        ({"technitium_dns_apex_domain": ""}, ["guest40.example.net"]),
    ],
    ids=["enabled", "disabled", "empty-apex-domain"],
)
def test_the_apex_domain_joins_the_zones_only_when_enabled_and_named(variables, overrides, expected):
    assert _render("technitium_dns_conditional_forwarder_zones", variables | overrides) == expected


def test_forwarder_tasks_drive_off_the_combined_zone_list(variables):
    variables["technitium_dns_dhcp_guest_fqdns"] = ["guest40.example.net", "guest41.example.net"]
    zones = _render("technitium_dns_conditional_forwarder_zones", variables)
    variables = dict(
        variables,
        technitium_dns_conditional_forwarder_zones=zones,
        technitium_dns_existing_zones=["example.net", "guest41.example.net"],
        technitium_dns_apply=True,
    )
    protect = _find(DNS_FORWARDERS, "Protect existing DHCP guest DNS zones")
    assert _render(protect["loop"], variables, wrap=False) == zones
    reader = _find(DNS_FORWARDERS, "Read existing DHCP guest conditional-forwarder records")
    api = {"technitium_dns_api_url": "http://192.0.2.53:5380", "technitium_dns_api_token": "t0k"}
    own = {key: trust_as_template(value) for key, value in reader["vars"].items()}
    assert _render(own["_urls"], variables | api | own, wrap=False) == [
        f"http://192.0.2.53:5380/api/zones/records/get?token=t0k&domain={zone}"
        for zone in ("example.net", "guest41.example.net")]
    creator = _find(DNS_FORWARDERS, "Create missing DHCP guest conditional-forwarder zones")
    assert _render(creator["loop"], variables, wrap=False) == ["guest40.example.net"]
    gated = [
        "Gather the resolver's default IPv4 gateway",
        "Require a default gateway for DHCP guest forwarding",
    ]
    for name in gated:
        assert _all(_find(DNS_FORWARDERS, name)["when"], variables)
        empty = dict(variables, technitium_dns_conditional_forwarder_zones=[])
        assert not _all(_find(DNS_FORWARDERS, name)["when"], empty)
    assert "technitium_dns_dhcp_guest_fqdns" not in (ROOT / DNS_FORWARDERS).read_text()
