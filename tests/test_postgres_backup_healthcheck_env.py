"""The health-check URL reaches pg-backup.sh only through its root-only environment file."""

import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/postgres"
URL = "https://healthcheck.invalid/secret-id"


def test_backup_script_reads_healthcheck_from_environment_file(tmp_path):
    block = yaml.safe_load((ROLE / "tasks/main/pg_dump_backups.yml").read_text())[0]["block"]
    tasks = [task for task in block if "ansible.builtin.template" in task]
    for task in tasks:
        action = task["ansible.builtin.template"]
        action.update(
            src=str(ROLE / "templates" / action["src"]),
            dest=str(tmp_path / Path(action["dest"]).name),
            owner=str(os.getuid()),
            group=str(os.getgid()),
        )
    defaults = {}
    for path in sorted((ROLE / "defaults/main").glob("*.yml")):
        defaults.update(yaml.safe_load(path.read_text()) or {})
    playbook = tmp_path / "playbook.yml"
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost",
        "connection": "local",
        "gather_facts": False,
        "vars": {
            **defaults,
            "ansible_python_interpreter": sys.executable,
            "postgres_backup_dir": str(tmp_path / "backups"),
            "postgres_backup_healthcheck_url": URL,
            "postgres_managed_databases_effective": [],
            "postgres_cluster_version": "18",
        },
        "tasks": tasks,
    }]))
    result = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(playbook)],
        cwd=ROOT, capture_output=True, text=True, check=False, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    holders = [path.name for path in tmp_path.glob("pg-backup.*") if URL in path.read_text()]
    assert holders == ["pg-backup.env"]
    assert (tmp_path / "pg-backup.env").stat().st_mode & 0o777 == 0o600
    assert "EnvironmentFile=-/etc/pg-backup.env" in (tmp_path / "pg-backup.service").read_text()

    curl = tmp_path / "bin/curl"
    curl.parent.mkdir()
    curl.write_text('#!/bin/sh\necho "$*" >> "$CURL_LOG"\nfor last do :; done\ncat "$last" >> "$CURL_LOG"\n')
    curl.chmod(0o755)
    log = tmp_path / "curl.log"
    path = f"{curl.parent}{os.pathsep}{os.environ['PATH']}"
    script = f'set -a; . "$1"; exec bash "{tmp_path}/pg-backup.sh"'
    for env_file, pings in (("/dev/null", []), (str(tmp_path / "pg-backup.env"), [f'url = "{URL}"'])):
        run = subprocess.run(
            ["bash", "-c", script, "run", env_file],
            env={"PATH": path, "CURL_LOG": str(log)},
            capture_output=True, text=True, check=False, timeout=60,
        )
        assert run.returncode == 0, run.stdout + run.stderr
        # The first line holds the arguments of curl, the second the file it reads.
        lines = log.read_text().splitlines() if log.exists() else []
        assert lines[1:] == pings
        assert not any(URL in line for line in lines[:1])
