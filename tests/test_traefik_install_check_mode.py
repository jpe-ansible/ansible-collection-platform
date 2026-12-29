"""A check run reads the installed Traefik version and previews only a real upgrade."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest


INSTALL = Path(__file__).resolve().parents[1] / "roles/traefik/tasks/install.yml"


@pytest.mark.parametrize(("installed", "previewed"), [("1.2.3", False), ("1.2.2", True)])
def test_check_run_previews_only_an_upgrade(tmp_path, installed, previewed):
    binary = tmp_path / "traefik"
    binary.write_text(f"#!/bin/sh\necho 'Version: {installed}'\n")
    binary.chmod(0o755)
    release = tmp_path / "v1.2.3"
    release.mkdir()
    (release / "traefik.tar.gz").touch()
    (release / "traefik_v1.2.3_checksums.txt").write_text(f"{hashlib.sha256().hexdigest()}  traefik.tar.gz\n")
    playbook = tmp_path / "play.yml"
    playbook.write_text(json.dumps([{
        "hosts": "localhost",
        "connection": "local",
        "gather_facts": False,
        "vars": {
            "ansible_python_interpreter": sys.executable,
            "traefik_bin_path": str(binary),
            "traefik_version": "1.2.3",
            "traefik_release_base": tmp_path.as_uri(),
            "traefik_release_url": (release / "traefik.tar.gz").as_uri(),
        },
        "tasks": [{"name": "Install", "ansible.builtin.include_tasks": str(INSTALL)}],
    }]))

    result = subprocess.run(
        ["ansible-playbook", "--check", "-i", "localhost,", str(playbook)],
        capture_output=True, text=True, check=False, timeout=60,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert ("Check mode skips the download-dependent" in result.stdout) is previewed, result.stdout
