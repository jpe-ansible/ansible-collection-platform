"""Run the record tasks of technitium_dns against a server that keeps its zones in memory."""

import json
import os
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
import yaml


ROLE = Path(__file__).resolve().parents[1] / "roles/technitium_dns"
ZONE, PARENT = "guests.example.test", "example.test"
INGRESS = "192.0.2.50"


@pytest.fixture
def server():
    """Serve records/get and records/add; `added` holds the names written."""
    zones = {ZONE: {}, PARENT: {}}
    added = []

    class Handler(BaseHTTPRequestHandler):
        def reply(self, **body):
            data = json.dumps({"status": "ok", **body}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            query = parse_qs(urlparse(self.path).query)
            rows = zones[query["zone"][0]].items()
            self.reply(response={"records": [
                {"name": name, "type": kind, "ttl": ttl, "rData": {"cname" if kind == "CNAME" else "ipAddress": value}}
                for name, (kind, ttl, value) in rows
            ]})

        def do_POST(self):
            body = {k: v[0] for k, v in parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode()).items()}
            assert urlparse(self.path).path == "/api/zones/records/add"
            added.append(body["domain"])
            zones[body["zone"]][body["domain"]] = (
                body["type"], int(body["ttl"]), body.get("cname") or body["ipAddress"])
            self.reply()

        def log_message(self, *args):
            pass

    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield httpd.server_port, zones, added
    httpd.shutdown()


def test_only_records_that_differ_are_written(server, tmp_path):
    port, zones, added = server
    zones[ZONE] = {
        f"right.{ZONE}": ("A", 3600, "192.0.2.10"),
        f"moved.{ZONE}": ("A", 3600, "192.0.2.99"),
        f"by-hand.{ZONE}": ("A", 3600, "192.0.2.98"),
        # A right record in the wrong zone does not count.
        f"web.{ZONE}": ("A", 3600, INGRESS),
    }
    zones[PARENT] = {f"new.{ZONE}": ("A", 3600, "192.0.2.12")}
    playbook = tmp_path / "play.yml"
    # The role's defaults and two of its task files; the sample values win as extra variables.
    include = [
        {"ansible.builtin.include_tasks": str(ROLE / "tasks/main" / name)}
        for name in ("infra_a_records.yml", "ingress_and_apex.yml")
    ]
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost", "gather_facts": False, "tasks": include,
        "vars_files": [str(path) for path in sorted((ROLE / "defaults/main").glob("*.yml"))],
    }]), encoding="utf-8")
    values = tmp_path / "values.yml"
    values.write_text(yaml.safe_dump({
        "technitium_dns_api_url": f"http://127.0.0.1:{port}", "technitium_dns_api_token": "fixture",
        "technitium_dns_host": "192.0.2.53", "technitium_dns_role": "primary", "technitium_dns_apply": True,
        "technitium_dns_live_zone_type": "Primary",
        "technitium_dns_zone": ZONE, "technitium_dns_ingress_domain": ZONE, "technitium_dns_apex_domain": PARENT,
        "technitium_dns_ingress_target_ip": INGRESS, "technitium_dns_ingress_fallback_ip": "",
        "technitium_dns_secondary_ips": [], "technitium_dns_query_log_enabled": False,
        "technitium_dns_inventory_cname_records": [], "technitium_dns_proxmox_endpoint_ips": [],
        "technitium_dns_a_records": [
            {"name": "right", "ip": "192.0.2.10"}, {"name": "moved", "ip": "192.0.2.11"},
            {"name": "new", "ip": "192.0.2.12"}],
        "technitium_dns_cname_records": [{"name": "alias", "target": "right"}],
        "technitium_dns_extra_a_records": [{"name": "outside", "ip": "192.0.2.13", "zone": PARENT}],
        "tofu_data": {"ingress": [{"name": "web"}, {"name": "named", "apex": False, "fqdn": f"named.{PARENT}"}]},
    }), encoding="utf-8")

    def run(*args):
        result = subprocess.run(
            ["ansible-playbook", "-i", "localhost,", "-c", "local", "-e", f"@{values}", *args, str(playbook)],
            env={**os.environ, "ANSIBLE_LOCAL_TEMP": str(tmp_path / "local"),
                 "ANSIBLE_REMOTE_TEMP": str(tmp_path / "remote"), "ANSIBLE_STDOUT_CALLBACK": "ansible.builtin.default"},
            capture_output=True, text=True, timeout=120, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
        return result.stdout

    expected = sorted([f"moved.{ZONE}", f"new.{ZONE}", f"alias.{ZONE}", f"outside.{PARENT}",
                       f"web.{PARENT}", f"named.{PARENT}"])
    preview = run("--check")
    assert added == []
    shown = json.loads("{" + preview.split('"_preview": {', 1)[1].split("}", 1)[0] + "}")
    assert shown == {"written": expected, "undeclared": [f"by-hand.{ZONE}"]}

    run()
    assert sorted(added) == expected
    assert zones[ZONE][f"moved.{ZONE}"] == ("A", 3600, "192.0.2.11")

    added.clear()
    run()
    assert added == []
