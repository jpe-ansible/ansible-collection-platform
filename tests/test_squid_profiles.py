"""Which client may reach what, read from the rendered proxy config."""

import pytest
import yaml
from ansible.errors import AnsibleError
from ansible.template import trust_as_template

from technitium_support import ROOT, _render


ROLE = ROOT / "roles/squid"
MACS = {"one": "00:00:5e:00:53:01", "two": "00:00:5e:00:53:02", "three": "00:00:5e:00:53:03"}


def config(profiles, hostvars=None):
    defaults = yaml.safe_load((ROLE / "defaults/main.yml").read_text(encoding="utf-8"))
    variables = {key: trust_as_template(value) if isinstance(value, str) else value
                 for key, value in defaults.items()}
    variables.update(
        ansible_managed="managed", inventory_hostname="proxy", groups={"pool": list(MACS), "empty": []},
        hostvars=hostvars or {host: {"container_mac": mac} for host, mac in MACS.items()},
        tofu_data={"constants": {"service_ports": {"squid_proxy": 3128}}}, **profiles)
    text = _render((ROLE / "templates/squid.conf.j2").read_text(encoding="utf-8"), variables, wrap=False)
    return [line for line in text.splitlines() if line and not line.startswith("#")]


def test_a_per_host_client_gets_only_its_own_names_before_any_shared_rule():
    lines = config({"squid_egress_profiles": {
        "all": {"group": "pool", "domains": ["shared.example.com"]},
        "own": {"hosts": ["one", "two"], "per_host": True, "domains": ["base.example.com"],
                "domains_by_host": {"one": ["a.example.com"], "two": ["b.example.com"]}},
    }})
    assert lines[-12:] == [
        f"acl own_one_clients arp {MACS['one']}",
        "acl own_one_domains dstdomain -n base.example.com a.example.com",
        "http_access allow own_one_clients own_one_domains",
        "http_access deny own_one_clients",
        f"acl own_two_clients arp {MACS['two']}",
        "acl own_two_domains dstdomain -n base.example.com b.example.com",
        "http_access allow own_two_clients own_two_domains",
        "http_access deny own_two_clients",
        f"acl all_clients arp {' '.join(MACS.values())}",
        "acl all_domains dstdomain -n shared.example.com",
        "http_access allow all_clients all_domains",
        "http_access deny all",
    ]


def test_a_public_web_client_is_refused_private_addresses_first():
    lines = config({"squid_egress_profiles": {
        "web": {"hosts": ["three"], "denied_destinations": ["192.0.2.0/24", "fc00::/7"]}}})
    assert lines[-5:] == [
        f"acl web_clients arp {MACS['three']}",
        "acl web_denied dst 192.0.2.0/24 fc00::/7",
        "http_access deny web_clients web_denied",
        "http_access allow web_clients",
        "http_access deny all",
    ]


def test_a_profile_without_clients_allows_nothing():
    lines = config({"squid_egress_profiles": {"none": {"group": "empty", "domains": ["a.example.com"]}}})
    assert not [line for line in lines if line.startswith("http_access allow")]
    assert lines[-1] == "http_access deny all"


@pytest.mark.parametrize(("profiles", "hostvars"), [
    ({}, None),
    ({"squid_egress_profiles": {"own": {"hosts": ["one"], "per_host": True, "domains_by_host": {}}}}, None),
    ({"squid_egress_profiles": {"all": {"hosts": ["one"], "domains": ["a.example.com"]}}}, {"one": {}}),
], ids=["no-profiles", "per-host-without-names", "client-without-mac"])
def test_missing_input_stops_the_render(profiles, hostvars):
    with pytest.raises(AnsibleError):
        config(profiles, hostvars)
