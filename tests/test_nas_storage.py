from pathlib import Path
import subprocess
import sys

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/nas_storage"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


GUARDS = [task["ansible.builtin.assert"]["that"] for task in TASKS if "ansible.builtin.assert" in task]


@pytest.mark.parametrize("shares, permitted", [(None, False), ("", False), ({}, False), ([], True)])
def test_only_an_explicit_list_can_remove_shares(shares, permitted):
    assert evaluate(GUARDS[0], nas_storage_shares=shares) == permitted


@pytest.mark.parametrize("name, path, valid", [
    ("docs", "/srv/docs", True), ("", "/srv/docs", False), ("../bad", "/srv/docs", False),
    ("docs", "relative", False), ("docs", "/srv/../", False), ("docs", "/", False),
    ("docs", "/srv/other", False), ("other", "/srv/docs", False),
])
def test_share_guards(name, path, valid):
    share = dict(name=name, path=path)
    shares = [share] if valid or name != "other" and path != "/srv/other" else [dict(name="docs", path="/srv/docs"), share]
    assert evaluate(GUARDS[1], item=share, nas_storage_shares=shares) == valid


@pytest.mark.parametrize("prefix, bao_token, permitted", [
    ("", "", False), ("../user", "", False), ("duplicate", "", False), ("fixture", "", True), ("fixture", "partial", False),
])
def test_managed_users_need_a_safe_prefix_and_complete_credentials_source(prefix, bao_token, permitted):
    item = dict(secret_prefix=prefix)
    assert evaluate(GUARDS[2], item=item, nas_storage_managed_users=[item, dict(secret_prefix="duplicate")],
                    nas_storage_bao_addr="", nas_storage_bao_token=bao_token, nas_storage_bao_path="") == permitted


@pytest.mark.parametrize("user, password, permitted", [
    (None, "fixture", False), ("fixture", None, False), ("root", "fixture", False),
    ("--bad", "fixture", False), ("share-user", "fixture", True),
])
def test_service_credentials_are_required(user, password, permitted):
    secrets = {key: value for key, value in (("test_user", user), ("test_password", password)) if value is not None}
    assert evaluate(GUARDS[3], item=dict(secret_prefix="test"), nas_storage_secrets=secrets,
                    nas_storage_username_field_suffix="_user", nas_storage_password_field_suffix="_password") == permitted


@pytest.mark.parametrize("interface", [{}, {"address": "fixture", "prefix": 24}])
def test_authentication_is_a_separate_directive(interface):
    templar = Templar(loader=DataLoader(), variables=dict(ansible_facts=dict(hostname="fixture", default_ipv4=interface),
                                                          nas_storage_smb_workgroup="WORKGROUP", nas_storage_smb_min_protocol="SMB3",
                                                          nas_storage_shares=[dict(name="docs")]))
    rendered = templar.template(trust_as_template((ROLE / "templates/smb.conf.j2").read_text(encoding="utf-8")))
    assert {"security = user", "map to guest = Never", "server min protocol = SMB3"} <= {line.strip() for line in rendered.splitlines()}


@pytest.mark.parametrize("visible, expected", [({}, "yes"), ({"browsable": None}, "yes"), ({"browsable": True}, "yes"), ({"browsable": False}, "no")])
def test_share_visibility(visible, expected):
    item = dict(name="docs", path="/srv/docs", **visible)
    templar = Templar(loader=DataLoader(), variables=dict(item=item, nas_storage_group_name="users"))
    rendered = templar.template(trust_as_template((ROLE / "templates/share.conf.j2").read_text(encoding="utf-8")))
    assert f"browsable = {expected}" in {line.strip() for line in rendered.splitlines()}


@pytest.mark.parametrize("stat", [{}, {"isdir": False}, {"isdir": True, "islnk": True}])
def test_missing_or_linked_share_is_refused(stat):
    assert not evaluate(GUARDS[4], item={"stat": stat})


def test_credential_read_is_scoped_and_private():
    read = next(task for task in TASKS if "ansible.builtin.uri" in task)
    assert read["no_log"] and read["ansible.builtin.uri"]["follow_redirects"] == "none"
    assert read["ansible.builtin.uri"]["use_proxy"] is False
    assert not evaluate(read["when"], nas_storage_managed_users=[{}], nas_storage_bao_path="")


@pytest.mark.parametrize("tag", ["all", "nas_storage", "nas_storage_samba"])
def test_empty_share_list_removes_shares_and_restarts_samba(tmp_path, tag):
    stale = tmp_path / "old.conf"
    stale.touch()
    cleanup = yaml.safe_load((ROLE / "tasks/no_shares.yml").read_text())
    cleanup[0]["ansible.builtin.find"]["paths"] = str(tmp_path)
    task_file = tmp_path / "no_shares.yml"
    task_file.write_text(yaml.safe_dump(cleanup))
    removal = yaml.safe_load((ROLE / "tasks/main.yml").read_text())[1]
    removal[next(key for key in removal if key.endswith("_tasks"))] = str(task_file)
    play = tmp_path / "play.yml"
    play.write_text(yaml.safe_dump([{
        "hosts": "localhost", "connection": "local", "gather_facts": False, "tasks": [removal],
        "vars": {"ansible_python_interpreter": sys.executable, "nas_storage_shares": []},
        "handlers": [{"name": "Restart smbd", "ansible.builtin.debug": {"msg": "smbd restarted"}}]}]))
    result = subprocess.run(["ansible-playbook", "-i", "localhost,", "--tags", tag, str(play)],
                            capture_output=True, text=True, timeout=60, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not stale.exists() and "smbd restarted" in result.stdout
