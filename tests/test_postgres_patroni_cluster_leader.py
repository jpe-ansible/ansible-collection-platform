"""Run the Patroni cluster leader wait against a local REST stand-in."""

import json
import os
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from role_task_support import REPO


TASK_FILE = REPO / "roles/postgres/tasks/main/patroni_bootstrap.yml"
TASK_NAME = "Wait for the cluster to elect a leader"


class _ClusterHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.requests += 1
        body = json.dumps(self.server.response).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def _run_wait(response, *, check_mode=False, active_state="active"):
    server = ThreadingHTTPServer(("127.0.0.1", 0), _ClusterHandler)
    server.response = response
    server.requests = 0
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        with TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            inventory = temporary_path / "inventory.ini"
            inventory.write_text(
                "[postgres]\n"
                "node-a ansible_connection=local\n"
                "node-b ansible_connection=local\n",
                encoding="utf-8",
            )
            # The copy retries without pauses, so the test does not wait out the real minute.
            tasks = temporary_path / "patroni_bootstrap.yml"
            tasks.write_text(
                TASK_FILE.read_text(encoding="utf-8").replace("  delay: 5\n", "  delay: 0\n"), encoding="utf-8"
            )
            playbook = temporary_path / "wait.yml"
            playbook.write_text(
                "---\n"
                "- hosts: postgres\n"
                "  gather_facts: false\n"
                "  vars:\n"
                "    postgres_ha_cluster_members: [node-a, node-b]\n"
                f"    postgres_ha_patroni_rest_port: {server.server_port}\n"
                "    postgres_ha_patroni_unit_status:\n"
                "      status:\n"
                f"        ActiveState: {active_state}\n"
                "  tasks:\n"
                "    - name: Load Patroni bootstrap tasks\n"
                f"      ansible.builtin.import_tasks: {tasks.as_posix()}\n",
                encoding="utf-8",
            )
            environment = os.environ.copy()
            environment["ANSIBLE_LOCAL_TEMP"] = str(temporary_path / "ansible-local")
            command = [
                "ansible-playbook",
                "--inventory",
                str(inventory),
                "--start-at-task",
                TASK_NAME,
                str(playbook),
            ]
            if check_mode:
                command.append("--check")
            result = subprocess.run(
                command,
                cwd=REPO,
                env=environment,
                capture_output=True,
                text=True,
                timeout=75,
                check=False,
            )
            return result, server.requests
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def test_patroni_cluster_wait_requires_a_leader_or_standby_leader():
    standby_result, standby_requests = _run_wait(
        {"members": [{"role": "standby_leader"}]}
    )
    assert standby_result.returncode == 0, standby_result.stdout + standby_result.stderr
    assert standby_requests == 1

    check_result, check_requests = _run_wait(
        {"members": []}, check_mode=True, active_state="inactive"
    )
    assert check_result.returncode == 0, check_result.stdout + check_result.stderr
    assert check_requests == 0

    no_leader_result, no_leader_requests = _run_wait({"members": []})
    assert no_leader_result.returncode != 0, no_leader_result.stdout + no_leader_result.stderr
    assert no_leader_requests == 13
