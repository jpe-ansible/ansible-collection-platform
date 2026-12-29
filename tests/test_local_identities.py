from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/local_identities"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("user", ["", "../root", "bad user", "fixture"])
def test_only_named_accounts_may_receive_sudo(user):
    assert evaluate(TASKS[0]["ansible.builtin.assert"]["that"], item={"user": user}) == (user == "fixture")


@pytest.mark.parametrize("key, directory, valid", [
    ("", "/srv/backup", False), ("key", "/", False), ("key", "/srv/../", False), ("key", "/srv/backup", True),
])
def test_ingress_requires_a_key_and_safe_ownership_target(key, directory, valid):
    assert evaluate(TASKS[1]["ansible.builtin.assert"]["that"], local_identities_backup_ingress_user="backup",
                    local_identities_backup_ingress_ssh_public_key=key, local_identities_backup_ingress_dir=directory) == valid


@pytest.mark.parametrize("user", ["", "root", "../root"])
def test_exclusive_ingress_keys_cannot_replace_root_access(user):
    assert not evaluate(TASKS[1]["ansible.builtin.assert"]["that"], local_identities_backup_ingress_user=user,
                        local_identities_backup_ingress_ssh_public_key="fixture", local_identities_backup_ingress_dir="")


def test_each_ingress_key_gets_its_own_line():
    task = next(task for task in TASKS if task["name"] == "Authorize the backup ingress key")
    templar = Templar(loader=DataLoader(), variables=dict(
        local_identities_backup_ingress_ssh_public_key="first",
        local_identities_backup_ingress_sqlite_rsync_ssh_public_key="second"))
    assert templar.template(trust_as_template(task["ansible.posix.authorized_key"]["key"])) == "first\nsecond"


@pytest.mark.parametrize("path", ["db.sqlite", "app/db.sqlite", "../db.sqlite", "app/a/db.sqlite", "app/db", "app/db.sqlite\nkey"])
def test_replica_key_is_confined_to_one_subdirectory(path):
    key = f'restrict,command="sqlite3_rsync --replica source /srv/backup/{path}" ssh-ed25519 fixture'
    assert evaluate(TASKS[2]["ansible.builtin.assert"]["that"], local_identities_backup_ingress_dir="/srv/backup",
                    local_identities_backup_ingress_sqlite_rsync_ssh_public_key=key) == (path == "app/db.sqlite")


@pytest.mark.parametrize("enabled, sudo, grant, revoke", [(False, [], False, False), (True, [], False, True), (True, ["ALL"], True, False)])
def test_sudo_grants_and_revocation(enabled, sudo, grant, revoke):
    values = dict(local_identities_enabled=True, item=dict(enabled=enabled, sudo=sudo))
    assert evaluate(TASKS[4]["when"], **values) == grant
    assert evaluate(TASKS[5]["when"], **values) == revoke
