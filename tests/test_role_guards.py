import os
import subprocess
from pathlib import Path

import pytest
import yaml


COLLECTION_ROOT = Path(__file__).resolve().parents[1]


def test_log_policy_changes_no_journal_by_default() -> None:
    role = COLLECTION_ROOT / "roles/log_policy"
    defaults = yaml.safe_load((role / "defaults/main.yml").read_text(encoding="utf-8"))
    tasks = yaml.safe_load((role / "tasks/main.yml").read_text(encoding="utf-8"))
    journald = [task for task in tasks if "journald" in str(task)]

    assert defaults["log_policy_journald_enabled"] is False
    assert journald
    assert all(task.get("when") == "log_policy_journald_enabled | bool" for task in journald)


def test_technitium_pin_has_a_recorded_checksum() -> None:
    defaults = yaml.safe_load(
        (COLLECTION_ROOT / "roles/technitium_install/defaults/main.yml").read_text(encoding="utf-8")
    )

    assert defaults["technitium_install_app_version"] in defaults["technitium_install_app_sha256s"]


@pytest.mark.parametrize(
    ("playbook", "expected_task"),
    [
        (
            "roles/host_guard/tests/missing_mount.yml",
            "Confirm the role failure names the missing mount",
        ),
        (
            "roles/docker_engine/tests/data_root_guard.yml",
            "Confirm the daemon JSON fallback refuses a non-empty root",
        ),
        (
            "roles/technitium_dns/tests/inventory_names.yml",
            "Confirm that disabled aliases leave the generated list empty",
        ),
        (
            "roles/technitium_dns/tests/serial_heal.yml",
            "Assert the heal decision for each case",
        ),
        (
            "roles/docker_engine/tests/registry_default.yml",
            "Confirm the first registry of the inventory is the mirror",
        ),
        (
            "roles/docker_engine/tests/proxy_option.yml",
            "Confirm the daemon JSON carries the proxy settings",
        ),
    ],
    ids=["missing-mount", "docker-data-root", "dns-inventory-names", "dns-serial-heal", "docker-registry-default", "docker-proxy-option"],
)
def test_role_guard_playbook(playbook: str, expected_task: str, tmp_path: Path) -> None:
    local_tmp = tmp_path / "local"
    remote_tmp = tmp_path / "remote"
    local_tmp.mkdir()
    remote_tmp.mkdir()

    env = os.environ.copy()
    roles_path = str(COLLECTION_ROOT / "roles")
    if env.get("ANSIBLE_ROLES_PATH"):
        roles_path = os.pathsep.join((roles_path, env["ANSIBLE_ROLES_PATH"]))
    env.update(
        {
            "ANSIBLE_LOCAL_TEMP": str(local_tmp),
            "ANSIBLE_REMOTE_TEMP": str(remote_tmp),
            "ANSIBLE_ROLES_PATH": roles_path,
        }
    )

    result = subprocess.run(
        [
            "ansible-playbook",
            "--inventory",
            "localhost,",
            "--connection",
            "local",
            str(COLLECTION_ROOT / playbook),
        ],
        cwd=COLLECTION_ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
        timeout=120,
    )
    output = result.stdout + result.stderr

    assert result.returncode == 0, output
    assert expected_task in output, output
