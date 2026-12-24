"""DNS ownership of the ingress names, and the router and certificate choices beside it."""

import pytest
import yaml
from ansible.template import trust_as_template

from technitium_support import ROOT, _all, _find, _render


DNS = "roles/technitium_dns/tasks/main/ingress_and_apex.yml"
RECORDS = "roles/technitium_dns/tasks/main/infra_a_records.yml"
ZONE, PARENT, INGRESS = "pve.example.com", "example.com", "192.0.2.50"


@pytest.fixture
def variables():
    defaults = yaml.safe_load(
        (ROOT / "roles/technitium_dns/defaults/main/02-ingress-and-apex.yml").read_text(encoding="utf-8"))
    return {
        **{key: trust_as_template(value) if isinstance(value, str) else value for key, value in defaults.items()},
        "tofu_data": {"ingress": [{
            "name": "proxmox", "apex": True, "fqdn": ZONE, "host_aliases": [f"proxmox.{PARENT}"],
            "tls_domains": [ZONE, f"proxmox.{PARENT}"],
        }]},
        "technitium_dns_zone": ZONE,
        "technitium_dns_zone_ttl": 3600,
        "technitium_dns_ingress_domain": ZONE,
        "technitium_dns_apex_domain": PARENT,
        "technitium_dns_ingress_target_ip": INGRESS,
        "technitium_dns_apply": True,
        "technitium_dns_role": "primary",
        "technitium_dns_proxmox_endpoint_a_records": [],
        "technitium_dns_live_records": {},
    }


@pytest.mark.parametrize("role", ["primary", "secondary"])
@pytest.mark.parametrize(("name", "zone"), [(ZONE, ZONE), (f"proxmox.{PARENT}", PARENT)])
def test_named_routes_use_one_ingress_target(variables, role, name, zone):
    assert name in _render("technitium_dns_explicit_ingress_names", variables)
    writer = _find("roles/technitium_dns/tasks/main/explicit_ingress_names.yml",
                   "Create explicitly named ingress A records")
    row = {**variables, "item": name, "technitium_dns_role": role,
           **{key: trust_as_template(value) for key, value in writer["vars"].items()}}
    assert _render("_ingress_record_zone", row) == zone
    # The parent zone has no transfer between the resolvers, so each one writes it.
    assert _all(writer["when"], row) is (role == "primary" or zone == PARENT)
    assert _render(writer["ansible.builtin.uri"]["body"]["ipAddress"], row, wrap=False) == INGRESS


def test_aliases_use_the_hostname_and_fall_back_to_the_route_name(variables):
    variables["tofu_data"] = {"ingress": [
        {"name": "plain"}, {"name": "twenty", "hostname": "crm"}, {"name": "blank", "hostname": ""},
        {"name": "root", "apex": True},
    ]}
    aliases = _render("technitium_dns_ingress_aliases", variables)
    assert sorted(aliases) == ["blank", "crm", "plain"]
    for name, domain in [("Create Traefik ingress alias A records", ZONE),
                         ("Create Traefik ingress alias apex A records", PARENT)]:
        writer = _find(DNS, name)
        row = {**variables, "technitium_dns_ingress_aliases": aliases, "item": "crm"}
        assert _render(writer["loop"], row, wrap=False) == aliases
        body = writer["ansible.builtin.uri"]["body"]
        assert _render(body["domain"], row, wrap=False) == f"crm.{domain}"
        assert _render(body["ipAddress"], row, wrap=False) == INGRESS


def test_an_ingress_name_gets_no_guest_record(variables):
    builder = _find("roles/technitium_dns/tasks/main/build_records.yml", "Build A records from inventory")
    guest = {"hostname": "crm", "container_ip": "192.0.2.10"}
    row = {**variables, "technitium_dns_guests": {"crm": guest}, "item": "crm"}
    assert _all(builder["when"], {**row, "technitium_dns_ingress_aliases": []})
    assert not _all(builder["when"], {**row, "technitium_dns_ingress_aliases": ["crm"]})


def test_ingress_ownership_disables_the_apex_health_writer(variables):
    task = _find("roles/technitium_dns/tasks/main/health_check.yml", "Configure the health-checked zone apex")
    variables["technitium_dns_apex_health_check_enabled"] = True
    assert not _all(task["when"], variables)
    variables["tofu_data"] = {"ingress": [{"name": "proxmox", "apex": True}]}
    assert _all(task["when"], variables)


def test_apex_cleanup_keeps_the_ingress_address(variables):
    task = _find(DNS, "Delete existing Proxmox endpoint apex A records")
    records = [{"type": "A", "name": ZONE, "rData": {"ipAddress": ip}} for ip in ["192.0.2.10", INGRESS]]
    variables["technitium_dns_existing_records"] = {"json": {"response": {"records": records}}}
    assert _render(task["loop"], variables, wrap=False) == records[:1]


def test_inventory_aliases_leave_live_names_alone(variables):
    writer = _find(RECORDS, "Create extra CNAME records (verbatim FQDN target)")
    explicit = {"name": "explicit", "target": "external.example.invalid"}
    available = {"name": "available", "target": "leased.example.invalid"}
    variables.update({
        "technitium_dns_existing_records": {"json": {"response": {"records": [
            {"type": "A", "name": f"OCCUPIED.{ZONE}"}, {"type": "CNAME", "name": f"existing.{ZONE}"},
            {"type": "CNAME", "name": f"explicit.{ZONE}"},
        ]}}},
        "technitium_dns_extra_cname_records": [explicit, {"name": "empty", "target": ""}],
        "technitium_dns_inventory_cname_records": [
            available, {"name": "occupied", "target": "leased.example.invalid"},
            {"name": "existing", "target": "leased.example.invalid"},
        ],
        **{key: trust_as_template(value) for key, value in writer["vars"].items()},
    })
    assert _render(writer["loop"], variables, wrap=False) == [explicit, available]
    body = writer["ansible.builtin.uri"]["body"]
    assert _render(body["domain"], {**variables, "item": explicit}, wrap=False) == f"explicit.{ZONE}"
    assert _render(body["cname"], {**variables, "item": explicit}, wrap=False) == explicit["target"]


def test_no_answering_ingress_changes_nothing(variables):
    task = _find(DNS, "Require a reachable ingress before changing cluster DNS ownership")
    checks = task["ansible.builtin.assert"]["that"]
    variables.update(technitium_dns_vip_probe={"failed": True}, technitium_dns_ingress_fallback_probe={"failed": True})
    assert not _all(checks, {**variables, "technitium_dns_ingress_target_ip": ""})
    assert not _all(checks, variables)
    assert _all(checks, {**variables, "technitium_dns_ingress_fallback_probe": {"failed": False}})
    names = [item["name"] for item in yaml.safe_load((ROOT / DNS).read_text(encoding="utf-8"))]
    for later in ["Stop the legacy apex writer before ingress takes DNS ownership",
                  "Delete existing Proxmox endpoint apex A records"]:
        assert names.index(task["name"]) < names.index(later)


def test_acme_zone_discovery_only_for_several_zones(variables):
    defaults = yaml.safe_load((ROOT / "roles/traefik/defaults/main.yml").read_text(encoding="utf-8"))
    expression = defaults["traefik_acme_route53_discovery"]
    row = {"traefik_base_domain": ZONE, "traefik_ingress_routes": variables["tofu_data"]["ingress"]}
    assert _render(expression, row, wrap=False)
    row["traefik_ingress_routes"] = [{"tls_domains": [ZONE, f"*.{ZONE}"]}]
    assert not _render(expression, row, wrap=False)


def test_a_router_prefers_the_explicit_name_over_the_apex(variables):
    task = _find("roles/traefik/tasks/routes.yml", "Build Traefik routers from the inventory ingress table")
    item = {**variables["tofu_data"]["ingress"][0], "fqdn": f"cluster.{PARENT}", "port": 8006,
            "backends": ["node.example.com"]}
    routes = _render(task["ansible.builtin.set_fact"]["traefik_routes"], {
        "item": item, "traefik_base_domain": ZONE, "traefik_health_check_interval_overrides": {},
        "traefik_health_check_interval": "10s", "traefik_health_check_timeout": "5s",
    }, wrap=False)
    assert routes[0]["fqdn"] == f"cluster.{PARENT}"
    assert routes[0]["host_aliases"] == [f"proxmox.{PARENT}"]
