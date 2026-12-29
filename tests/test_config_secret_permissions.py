"""Run the configuration tasks against temporary local files."""

import copy
import os
import stat
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _flatten(tasks):
    for task in tasks:
        yield task
        for key in ("block", "rescue", "always"):
            yield from _flatten(task.get(key, []))


def _task(tasks, module, predicate):
    return next(
        task for task in _flatten(tasks)
        if module in task and predicate(task[module])
    )


def _protection_tasks(tasks, register):
    found = []
    for task in _flatten(tasks):
        if task.get("register") == register:
            found.append(task)
        if task.get("loop") == "{{ " + register + ".files }}":
            found.append(task)
    return found


def _run(tmp_path, tasks, variables):
    playbook = tmp_path / "playbook.yml"
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost",
        "connection": "local",
        "gather_facts": False,
        "vars": {
            "ansible_python_interpreter": sys.executable,
            "test_secret": "stand-in",
            **variables,
        },
        "tasks": tasks,
    }]))
    result = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(playbook)],
        cwd=ROOT, capture_output=True, text=True, check=False, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_config_and_backup_modes(tmp_path):
    uid, gid = str(os.getuid()), str(os.getgid())
    fixture = tmp_path / "config.j2"
    fixture.write_text("password={{ test_secret }}\n")
    haproxy_path = tmp_path / "haproxy.cfg"
    keepalived_path = tmp_path / "keepalived.conf"
    for path in (haproxy_path, keepalived_path):
        path.write_text("old password\n")
        path.chmod(0o644)
    Path(str(haproxy_path) + ".backup").write_text("old backup\n")
    Path(str(haproxy_path) + ".backup").chmod(0o644)

    haproxy = yaml.safe_load((ROOT / "roles/haproxy/tasks/main.yml").read_text())
    keepalived = yaml.safe_load((ROOT / "roles/keepalived/tasks/main.yml").read_text())
    haproxy_copy = copy.deepcopy(_task(
        haproxy, "ansible.builtin.copy", lambda action: action.get("remote_src")
    ))
    haproxy_template = copy.deepcopy(_task(
        haproxy, "ansible.builtin.template",
        lambda action: action.get("src") == "haproxy.cfg.j2",
    ))
    keepalived_template = copy.deepcopy(_task(
        keepalived, "ansible.builtin.template",
        lambda action: action.get("src") == "keepalived.conf.j2",
    ))
    haproxy_copy["ansible.builtin.copy"].update(
        src=str(haproxy_path), owner=uid, group=gid
    )
    haproxy_template["ansible.builtin.template"].update(
        src=str(fixture), owner=uid, group=gid
    )
    keepalived_template["ansible.builtin.template"].update(
        src=str(fixture), owner=uid, group=gid
    )
    for task in (haproxy_template, keepalived_template):
        task["ansible.builtin.template"].pop("validate", None)
        task.pop("notify", None)

    selected = [haproxy_copy, haproxy_template]
    selected.extend(_protection_tasks(haproxy, "haproxy_config_backups"))
    selected.append(keepalived_template)
    selected.extend(_protection_tasks(keepalived, "keepalived_config_backups"))
    for task in selected:
        action = task.get("ansible.builtin.file")
        if action:
            action.update(owner=uid, group=gid)
    _run(tmp_path, selected, {
        "haproxy_config_file": str(haproxy_path),
        "keepalived_config_file": str(keepalived_path),
        "keepalived_manage_services": False,
    })

    files = [haproxy_path, keepalived_path, *haproxy_path.parent.glob("haproxy.cfg.*~"),
             *haproxy_path.parent.glob("haproxy.cfg.backup.*~"),
             Path(str(haproxy_path) + ".backup"), *keepalived_path.parent.glob("keepalived.conf.*~")]
    assert len(files) >= 5
    assert all(stat.S_IMODE(path.stat().st_mode) == 0o600 for path in files)
