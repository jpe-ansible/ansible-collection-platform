"""The restic_backup role refuses inputs that would fail only when the backup runs."""

from pathlib import Path

import pytest
import yaml

from role_task_support import evaluate


TASKS = yaml.safe_load(
    (Path(__file__).resolve().parents[1] / "roles/restic_backup/tasks/main.yml").read_text(encoding="utf-8")
)
REPOSITORY = {"endpoint": "s3.example.test", "bucket": "fixture", "access_key_id": "id", "secret_access_key": "key"}


def _task(name):
    return next(task for task in TASKS if task["name"] == name)


@pytest.mark.parametrize("enabled, change, accepted", [
    (True, {}, True), (False, {"bucket": ""}, True), *((True, {field: ""}, False) for field in REPOSITORY),
])
def test_an_enabled_repository_is_complete(enabled, change, accepted):
    task = _task("Require the target and the key pair of each enabled repository")
    repositories = [REPOSITORY | change | {"name": "fixture", "enabled": enabled}]
    results = [
        evaluate(task["ansible.builtin.assert"]["that"], restic_backup_repositories=repositories, item=field)
        for field in task["loop"]
    ]
    assert all(results) == accepted


@pytest.mark.parametrize("name, accepted", [
    ("", True), ("app_db-1.x", True), ("app'; id #", False), ("app db", False), ("-app", False),
])
def test_the_database_name_is_plain(name, accepted):
    checks = _task("Require a plain database name")["ansible.builtin.assert"]["that"]
    assert evaluate(checks, restic_backup_db_name=name) == accepted
