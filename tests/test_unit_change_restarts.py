"""Run supplied unit tasks against a local service stand-in."""

import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/pve_host_systemd_units"


def _flatten(tasks):
    for task in tasks:
        yield task
        for key in ("block", "rescue", "always"):
            yield from _flatten(task.get(key, []))


def _playbook(tmp_path, contracts):
    tasks = yaml.safe_load((ROLE / "tasks/main.yml").read_text())
    handlers = yaml.safe_load((ROLE / "handlers/main.yml").read_text())
    for task in _flatten(tasks):
        copy_action = task.get("ansible.builtin.copy")
        if copy_action and copy_action.get("dest") == "/etc/systemd/system/{{ item.name }}":
            copy_action["dest"] = str(tmp_path / "{{ item.name }}")
            copy_action.update(owner=str(os.getuid()), group=str(os.getgid()))
        service_action = task.pop("ansible.builtin.systemd", None)
        if service_action:
            task["ansible.builtin.debug"] = {
                "msg": "{{ item.name }}=" + service_action["state"]
            }
            task["check_mode"] = False
    for handler in handlers:
        handler.pop("ansible.builtin.systemd", None)
        handler["ansible.builtin.debug"] = {"msg": "daemon-reload"}
    playbook = tmp_path / "playbook.yml"
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost",
        "connection": "local",
        "gather_facts": False,
        "vars": {
            "ansible_python_interpreter": sys.executable,
            "pve_host_systemd_units_contracts": contracts,
        },
        "tasks": tasks,
        "handlers": handlers,
    }]))
    return playbook


def _run(tmp_path, contracts):
    return subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(_playbook(tmp_path, contracts))],
        cwd=ROOT, capture_output=True, text=True, check=False, timeout=60,
    )


def test_unit_change_restarts_only_started_services(tmp_path):
    unit = "[Unit]\n[Service]\nExecStart=/usr/bin/true\n"
    old = "[Unit]\n[Service]\nExecStart=/usr/bin/false\n"
    (tmp_path / "changed.service").write_text(old)
    (tmp_path / "unchanged.service").write_text(unit)
    (tmp_path / "stopped.service").write_text(old)
    contracts = [
        {"name": "changed.service", "content": unit, "state": "started"},
        {"name": "unchanged.service", "content": unit, "state": "started"},
        {"name": "stopped.service", "content": unit, "state": "stopped"},
    ]
    result = _run(tmp_path, contracts)
    output = result.stdout + result.stderr

    assert result.returncode == 0, output
    assert "unchanged.service=started" in output
    assert "stopped.service=stopped" in output
    assert output.count("changed.service=restarted") == 1
    assert output.index("daemon-reload") < output.index("changed.service=restarted")
