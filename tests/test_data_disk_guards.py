"""Run the role mount guards against recorded facts and local files."""

from pathlib import Path
import subprocess
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = yaml.safe_load((ROOT / "roles/data_disk/tasks/main.yml").read_text())


@pytest.mark.parametrize("has_file,point_dev,parent_dev,root_dev,source,reject,trailing_slash", [
    (False, 10, 10, 10, None, False, False), (True, 10, 10, 10, None, True, False),
    (True, 20, 20, 10, None, True, False), (False, 20, 10, 10, "declared", False, True),
    (False, 20, 10, 10, "other", True, False),
])
def test_mount_guards(tmp_path, has_file, point_dev, parent_dev, root_dev, source, reject, trailing_slash):
    point = tmp_path / "mount"
    point.mkdir()
    if has_file:
        (point / "kept").touch()
    devices = {}
    for name in ("declared", "other"):
        target = tmp_path / f"{name}-device"
        target.touch()
        devices[name] = tmp_path / name
        devices[name].symlink_to(target)
    mount_point = str(point) + ("/" if trailing_slash else "")
    values = {"data_disk_mount_point": mount_point, "data_disk_device": str(devices["declared"]),
              "data_disk_root_stat": {"stat": {"dev": root_dev}}, "data_disk_parent_stat": {"stat": {"dev": parent_dev}},
              "data_disk_mount_point_stat": {"stat": dict(exists=True, isdir=True, islnk=False, dev=point_dev)},
              "ansible_facts": {"mounts": [] if source is None else [{"mount": str(point), "device": str(devices[source])}]}}
    guards = [t for t in TASKS if "find" in t or "data_disk_mount_point_contents" in str(t)
              or "data_disk_mounted_mounts" in str(t) or "readlink" in str(t)]
    play = tmp_path / "play.yml"
    play.write_text(yaml.safe_dump([{"hosts": "localhost", "connection": "local", "gather_facts": False,
                                     "vars": {"ansible_python_interpreter": sys.executable, **values}, "tasks": guards}]))
    result = subprocess.run(["ansible-playbook", "-i", "localhost,", str(play)], cwd=ROOT,
                            capture_output=True, text=True, timeout=60, check=False)
    assert (result.returncode != 0) == reject, result.stdout + result.stderr
    if source == "declared":
        second = subprocess.run(["ansible-playbook", "-i", "localhost,", str(play)], cwd=ROOT,
                                capture_output=True, text=True, timeout=60, check=False)
        assert second.returncode == 0 and "changed=0" in second.stdout
