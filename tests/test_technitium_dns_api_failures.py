"""Run Technitium DNS tasks and the health script against a refusing local API."""

import json
import os
import shlex
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

from jinja2 import Environment, StrictUndefined
import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/technitium_dns"
ZONE = "example.test"


def test_refused_forwarder_write_fails(tmp_path):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            requests.append(urlparse(self.path).path)
            body = json.dumps({"status": "error", "errorMessage": "refused"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        playbook = tmp_path / "play.yml"
        playbook.write_text(yaml.safe_dump([{
            "hosts": "localhost",
            "gather_facts": False,
            "vars": {
                "technitium_dns_api_url": f"http://127.0.0.1:{server.server_port}",
                "technitium_dns_api_token": "fixture",
                "technitium_dns_api_timeout": 2,
                "technitium_dns_apply": True,
                "technitium_dns_role": "primary",
                "technitium_dns_zone": ZONE,
                "technitium_dns_existing_zones": [ZONE],
                "technitium_dns_forwarders": ["https://resolver.example.test/dns-query"],
                "technitium_dns_forwarder_protocol": "Tls",
                "technitium_dns_edns_client_subnet": False,
            },
            "tasks": [{"ansible.builtin.include_tasks": str(ROLE / "tasks/main/forwarders_and_zones.yml")}],
        }]), encoding="utf-8")
        result = subprocess.run(
            ["ansible-playbook", "-i", "localhost,", "-c", "local", str(playbook)],
            env={**os.environ,
                 "ANSIBLE_LOCAL_TEMP": str(tmp_path / "local"),
                 "ANSIBLE_REMOTE_TEMP": str(tmp_path / "remote"),
                 "ANSIBLE_STDOUT_CALLBACK": "ansible.builtin.default"},
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    finally:
        server.shutdown()
        thread.join(timeout=5)

    assert requests == ["/api/settings/set"], result.stdout + result.stderr
    assert result.returncode != 0, result.stdout + result.stderr


def test_missing_soa_serial_fails(tmp_path):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(urlparse(self.path).path)
            body = json.dumps({"status": "ok", "response": {"records": [
                {"type": "SOA", "rData": {}}
            ]}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        playbook = tmp_path / "play.yml"
        playbook.write_text(yaml.safe_dump([{
            "hosts": "localhost",
            "gather_facts": False,
            "vars": {
                "technitium_dns_api_url": f"http://127.0.0.1:{server.server_port}",
                "technitium_dns_api_token": "fixture",
                "technitium_dns_api_timeout": 2,
                "technitium_dns_apply": True,
                "technitium_dns_zone": ZONE,
            },
            "tasks": [{"ansible.builtin.include_tasks": str(ROLE / "tasks/main/read_soa_serial.yml")}],
        }]), encoding="utf-8")
        result = subprocess.run(
            ["ansible-playbook", "-i", "localhost,", "-c", "local", str(playbook)],
            env={**os.environ,
                 "ANSIBLE_LOCAL_TEMP": str(tmp_path / "local"),
                 "ANSIBLE_REMOTE_TEMP": str(tmp_path / "remote"),
                 "ANSIBLE_STDOUT_CALLBACK": "ansible.builtin.default"},
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    finally:
        server.shutdown()
        thread.join(timeout=5)

    assert requests == ["/api/zones/records/get"], result.stdout + result.stderr
    assert result.returncode != 0, result.stdout + result.stderr


@pytest.mark.parametrize("failure", ["read", "add", "delete"])
def test_health_script_stops_when_the_api_refuses_a_request(tmp_path, failure):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def reply(self, body):
            data = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            path = urlparse(self.path).path
            requests.append(path)
            if path == "/api/user/login":
                self.reply({"status": "ok", "token": "fixture"})
            else:
                operation = path.removeprefix("/api/zones/records/")
                self.reply({"status": "error" if failure == operation else "ok"})

        def do_GET(self):
            requests.append(urlparse(self.path).path)
            if failure == "read":
                self.reply({"status": "error"})
            else:
                records = ([{"type": "A", "rData": {"ipAddress": "127.0.0.2"}}]
                           if failure == "delete" else [])
                self.reply({"status": "ok", "response": {"records": records}})

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        template = (ROLE / "templates/technitium-apex-health.sh.j2").read_text(encoding="utf-8")
        environment = Environment(undefined=StrictUndefined)
        environment.filters["quote"] = shlex.quote
        script = tmp_path / "health.sh"
        script.write_text(environment.from_string(template).render(
            ansible_managed="test",
            technitium_dns_zone=ZONE,
            technitium_dns_api_url=f"http://127.0.0.1:{server.server_port}",
            technitium_dns_apex_health_check_port=server.server_port,
            technitium_dns_apex_health_check_ttl=60,
            technitium_dns_apex_health_check_timeout=2,
            technitium_dns_apex_health_check_targets=["localhost"],
        ), encoding="utf-8")
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        getent = bin_dir / "getent"
        getent.write_text("#!/bin/sh\nprintf '127.0.0.1 STREAM localhost\\n'\n", encoding="utf-8")
        getent.chmod(0o755)
        result = subprocess.run(
            ["bash", str(script)],
            env={**os.environ,
                 "PATH": f"{bin_dir}:{os.environ['PATH']}",
                 "TECHNITIUM_DNS_ADMIN_USER": "admin",
                 "TECHNITIUM_DNS_ADMIN_PASSWORD": "fixture"},
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    finally:
        server.shutdown()
        thread.join(timeout=5)

    assert result.returncode != 0, result.stdout + result.stderr
    expected = ["/api/user/login", "/api/zones/records/get"]
    if failure == "add":
        expected.append("/api/zones/records/add")
    if failure == "delete":
        expected.extend(["/api/zones/records/add", "/api/zones/records/delete"])
    assert requests == expected
    if failure == "delete":
        assert "REMOVED" not in result.stdout
    else:
        assert "ADDED" not in result.stdout
