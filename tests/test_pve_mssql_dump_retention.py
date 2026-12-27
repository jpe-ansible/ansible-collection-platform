from pathlib import Path

import pytest
import yaml

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/pve_mssql_dump_retention"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


PREFIX = "pve_mssql_dump_retention_"
VALID = dict(source_dir="/dumps", archive_dir="/store/archive", archive_pool="fixture", age_days=30, keep_newest=5, max_dirs_per_run=40)


def accepts(filename, index, **values):
    tasks = yaml.safe_load((ROLE / f"tasks/{filename}.yml").read_text(encoding="utf-8"))
    return evaluate(tasks[index]["ansible.builtin.assert"]["that"], **{PREFIX + key: value for key, value in values.items()})


@pytest.mark.parametrize("change", [
    {}, {"source_dir": "/"}, {"archive_dir": ""}, {"source_dir": "relative"}, {"archive_dir": "relative"},
    {"archive_dir": "/dumps/"}, {"age_days": -1}, {"keep_newest": -1}, {"max_dirs_per_run": 0}, {"archive_pool": ""},
])
def test_paths_and_limits(change):
    assert accepts("prepare", 0, **(VALID | change)) == (change == {})


@pytest.mark.parametrize("slot", [0, 1, 2])
@pytest.mark.parametrize("error", [{"islnk": True}, {"isdir": False}])
def test_rejects_links_and_non_directories(slot, error):
    dirs = [{"stat": dict(exists=True, isdir=True, islnk=False)} for index in range(3)]
    dirs[slot]["stat"].update(error)
    assert not accepts("prepare", 3, source_stat=dirs[0], archive_stats={"results": dirs[1:]})


@pytest.mark.parametrize("mounts, ok", [
    ([], False), (["/store fixture zfs"], True), (["/store fixture/backups zfs"], True),
    (["/store wrong/backups zfs"], False), (["/store fixture ext4"], False),
    (["/store fixture zfs", "/store/archive other zfs"], False),
])
def test_requires_the_selected_pool_and_no_overmount(mounts, ok):
    assert accepts("prepare", 6, mount_table=mounts, **VALID) == ok


@pytest.mark.parametrize("index, key", [(2, "final_stat"), (5, "partial_stat")])
@pytest.mark.parametrize("stat", [dict(isreg=False), dict(isreg=True, islnk=True)])
def test_refuses_non_regular_archive_paths(index, key, stat):
    assert not accepts("archive_one", index, **{key: {"stat": stat}})


@pytest.mark.parametrize("members", [["dump"], ["dump", "dump"], ["dump", "dump/file"]])
def test_archive_requires_complete_unique_members(members):
    assert accepts("verify_archive", -1, archive_members={"stdout_lines": members}, source_members={"files": [{}]}) == (len(set(members)) == 2)


@pytest.mark.parametrize("task", [0, 1, 3])
def test_failed_verification_commands_stop_pruning(task):
    step = yaml.safe_load((ROLE / "tasks/verify_archive.yml").read_text(encoding="utf-8"))[task]
    assert evaluate(step["failed_when"], **{step["register"]: {"rc": 1}})
