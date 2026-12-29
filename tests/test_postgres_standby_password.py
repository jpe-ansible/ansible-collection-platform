"""A running standby gets the current replication password, and nothing else of it changes."""

import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "roles/postgres/tasks/main/standby_bootstrap.yml"


def _point_to(tasks, pgpass):
    """Give the task that writes .pgpass a path and an owner that this test may use."""
    for task in tasks:
        _point_to(task.get("block", []), pgpass)
        copy = task.get("ansible.builtin.copy", {})
        if copy.get("dest", "").endswith("/.pgpass"):
            copy.update(dest=str(pgpass), owner=str(os.getuid()), group=str(os.getgid()))


def test_running_standby_gets_the_current_password(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    (data / "standby.signal").touch()
    pgpass = tmp_path / "pgpass"
    pgpass.write_text("primary.example:5432:replication:replicator:old\n", encoding="utf-8")
    tasks = yaml.safe_load(TASKS.read_text(encoding="utf-8"))
    _point_to(tasks, pgpass)
    playbook = tmp_path / "playbook.yml"
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost",
        "connection": "local",
        "gather_facts": False,
        "vars": {
            "ansible_python_interpreter": sys.executable,
            "postgres_replication_enabled": True,
            "postgres_role": "standby",
            "postgres_data_dir": str(data),
            "postgres_primary_fqdn": "primary.example",
            "postgres_port": 5432,
            "postgres_replication_user": "replicator",
            "postgres_replication_password": "new",
        },
        "tasks": tasks,
    }]), encoding="utf-8")
    run = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(playbook)],
        cwd=ROOT, capture_output=True, text=True, check=False, timeout=60,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert pgpass.read_text(encoding="utf-8") == "primary.example:5432:replication:replicator:new\n"
    assert pgpass.stat().st_mode & 0o777 == 0o600
    assert [path.name for path in data.iterdir()] == ["standby.signal"]
