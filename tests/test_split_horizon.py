"""Records that answer by the VLAN a client asks from."""

import json

import yaml

from technitium_support import ROOT, _all, _find, _render


SPLIT = "roles/technitium_dns/tasks/split_horizon.yml"
DNS = "roles/technitium_dns/tasks/main/ingress_and_apex.yml"


def _record_data(variables):
    start = _find(SPLIT, "Initialize Split Horizon record data with the current ingress target")
    add = _find(SPLIT, "Add each ingress VLAN CIDR and VIP to Split Horizon record data")
    key = "technitium_dns_split_horizon_record_data"
    data = {name: [_render(value, variables, wrap=False) for value in values]
            for name, values in start["ansible.builtin.set_fact"][key].items()}
    for vlan, vip in variables["tofu_data"]["ingress_vips_by_vlan"].items():
        data = _render(add["ansible.builtin.set_fact"][key],
                       {**variables, key: data, "item": {"key": vlan, "value": vip}}, wrap=False)
    return data


def test_the_record_holds_each_vlan_and_is_written_only_when_it_differs():
    writer = _find(SPLIT, "Create or update Split Horizon APP records when data differs")
    variables = {
        "technitium_dns_ingress_target_ip": "203.0.113.10",
        "technitium_dns_role": "primary",
        "technitium_dns_split_horizon_app_name": "Split Horizon",
        "tofu_data": {
            "ingress_vips_by_vlan": {"vlan20": "192.0.2.20", "vlan30": "198.51.100.30"},
            "vlan_cidrs": {"vlan20": "192.0.2.0/24", "vlan30": "198.51.100.0/24"},
        },
    }
    variables["technitium_dns_split_horizon_record_data"] = _record_data(variables)
    body = writer["ansible.builtin.uri"]["body"]

    def row(*records):
        found = {**variables, "item": {"item": "llm", "json": {"response": {"records": list(records)}}}}
        for name, expression in writer["vars"].items():
            found[name] = _render(expression, found, wrap=False)
        return found

    wanted = json.loads(_render(body["recordData"], row(), wrap=False))
    assert wanted == {
        "192.0.2.0/24": ["192.0.2.20"], "198.51.100.0/24": ["198.51.100.30"],
        "private": ["203.0.113.10"], "public": ["203.0.113.10"],
    }

    def live(data):
        return {"type": "APP", "rData": {"appName": "Split Horizon", "classPath": "SplitHorizon.SimpleAddress",
                                         "recordData": json.dumps(data)}}

    assert not _all(writer["when"], row(live(wanted)))
    assert _all(writer["when"], row(live({**wanted, "public": ["198.51.100.99"]})))
    assert (body["type"], body["classPath"]) == ("APP", "SplitHorizon.SimpleAddress")


def test_one_address_keeps_plain_records():
    include = _find(DNS, "Configure Split Horizon app and records for multiple ingress VLANs")
    aliases = _find(DNS, "Create Traefik ingress alias A records")
    vips = {"vlan20": "192.0.2.20"}
    variables = {
        "technitium_dns_apply": True, "technitium_dns_ingress_aliases": ["llm", "grafana"],
        "technitium_dns_split_horizon_names": ["llm"], "tofu_data": {"ingress_vips_by_vlan": vips},
    }
    assert not _all(include["when"], variables)
    assert _render(aliases["loop"], variables, wrap=False) == ["llm", "grafana"]
    vips["vlan30"] = "198.51.100.30"
    assert _all(include["when"], variables)
    assert _render(aliases["loop"], variables, wrap=False) == ["grafana"]


def test_the_app_comes_from_the_mirror():
    defaults = yaml.safe_load(
        (ROOT / "roles/technitium_dns/defaults/main/03-forwarders-and-query-log.yml").read_text(encoding="utf-8"))
    version = defaults["technitium_dns_split_horizon_app_version"]
    variables = {
        "technitium_dns_query_log_app_mirror_endpoint": "https://s3.example.net/artifacts",
        "technitium_dns_split_horizon_app_version": version,
    }
    filename = _render(defaults["technitium_dns_split_horizon_app_filename"], variables, wrap=False)
    assert filename == f"SplitHorizonApp-{version}.zip"
    variables["technitium_dns_split_horizon_app_filename"] = filename
    assert (_render(defaults["technitium_dns_split_horizon_app_url"], variables, wrap=False)
            == f"https://s3.example.net/artifacts/technitium/{filename}")
    installer = _find(SPLIT, "Install the Split Horizon app from the internal object-storage mirror")
    assert "technitium_dns_split_horizon_app_url" in installer["ansible.builtin.uri"]["url"]
