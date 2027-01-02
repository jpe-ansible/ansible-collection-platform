"""The identities that the proxmox_backup_server role creates and publishes."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from test_proxmox_backup_server_contract import ROLE, TASKS, load_yaml, run_tasks


class SecretStore(BaseHTTPRequestHandler):
    def do_GET(self):
        data = self.server.leaves.get(self.path)
        self.send_response(200 if data else 404)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"data": {"data": data}} if data else {"errors": []}).encode())

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.leaves[self.path] = json.loads(body)["data"]
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args):
        pass


@pytest.fixture
def secret_store():
    server = ThreadingHTTPServer(("127.0.0.1", 0), SecretStore)
    server.leaves = {}
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()


IDENTITIES = (
    ("platform/pbs/pve-nodes", "pve-backup@pbs", "pve", [("/datastore/backup", "DatastoreBackup")]),
    ("apps/metrics", "exporter@pbs", "metrics", [("/datastore/backup", "DatastoreAudit"), ("/system/status", "Audit")]),
)


def test_each_identity_gets_its_own_token_and_only_its_rights(tmp_path, secret_store):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    calls = tmp_path / "calls"
    stub = binary_dir / "proxmox-backup-manager"
    fingerprint = ":".join(["ab"] * 32)
    stub.write_text(
        '#!/bin/sh\necho "$*" >> "$PBS_CALLS"\ncase "$1 $2" in\n'
        """"user generate-token") printf 'Result: {"tokenid": "%s!%s", "value": "made-up-%s"}' "$3" "$4" "$3" ;;\n"""
        f'"cert info") echo "Fingerprint (sha256): {fingerprint}" ;;\n'
        '*) echo "[]" ;;\nesac\n'
    )
    stub.chmod(0o755)
    includes = [{**task, "ansible.builtin.include_tasks": str(TASKS / "backup_identity.yml")}
                for task in load_yaml(TASKS / "main.yml")
                if task.get("ansible.builtin.include_tasks") == "backup_identity.yml"]
    result = run_tasks(tmp_path, includes, {
        **load_yaml(ROLE / "defaults/main.yml"),
        "proxmox_backup_server_datastore_name": "backup",
        "proxmox_backup_server_publish_openbao": True,
        "proxmox_backup_server_metrics_openbao_path": "apps/metrics",
    }, binary_dir, {
        "ANSIBLE_RUN_TAGS": "pbs_identity", "ANSIBLE_PIPELINING": "true",
        "PBS_CALLS": str(calls), "BAO_TOKEN": "test", "BAO_ADDR": f"http://127.0.0.1:{secret_store.server_port}",
    })
    output = result.stdout + result.stderr
    assert result.returncode == 0 and "made-up-" not in output, output
    assert calls.read_text().splitlines() == [call for _path, user, token, grants in IDENTITIES for call in (
        "user list --output-format json",
        f"user create {user}",
        f"user list-tokens {user} --output-format json",
        f"user generate-token {user} {token}",
        "acl list --output-format json",
        *[f"acl update {where} {role} --auth-id {who} --propagate true"
          for who in (user, f"{user}!{token}") for where, role in grants],
        "cert info",
    )]
    assert secret_store.leaves == {f"/v1/secret/data/{path}": {
        "PBS_TOKEN_ID": f"{user}!{token}", "PBS_TOKEN_SECRET": f"made-up-{user}",
        "PBS_FINGERPRINT": fingerprint, "PBS_DATASTORE": "backup",
    } for path, user, token, _grants in IDENTITIES}
