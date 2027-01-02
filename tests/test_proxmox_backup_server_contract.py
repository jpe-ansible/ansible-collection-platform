"""Contract checks for the proxmox_backup_server role.

Static checks read the role's task files and defaults. The status
collector checks live in test_proxmox_backup_server_status.py.
"""

import hashlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

import pytest
import yaml

ROLE = Path(__file__).resolve().parents[1] / "roles/proxmox_backup_server"
ROOT = ROLE.parents[1]
TASKS = ROLE / "tasks"
TEMPLATES = ROLE / "templates"

# Any task whose text mentions one of these handles the OpenBao token or the
# PVE token secret, so it must not print its output.
SECRET_MARKERS = (
    "BAO_TOKEN",
    "X-Vault-Token",
    "PBS_TOKEN_SECRET",
    "generate-token",
    "generated_token",
    "token_create",
    "bao_data",
    "bao_merged",
    "bao_read",
    "bao_readback",
)

PARSE_FAILURE_MSG = (
    "token was created but its value could not be parsed; run user delete-token and re-converge"
)


def load_yaml(path):
    return yaml.safe_load(path.read_text())


def flatten(tasks):
    for task in tasks:
        if "block" in task:
            yield from flatten(task["block"])
            yield from flatten(task.get("rescue", []))
        else:
            yield task


def all_tasks():
    for path in sorted(TASKS.glob("*.yml")):
        for task in flatten(load_yaml(path) or []):
            yield path.name, task


def tasks_by_name():
    return {task["name"]: task for filename, task in all_tasks() if task.get("name")}


def run_tasks(tmp_path, tasks, variables, binary_dir, extra_env):
    playbook = tmp_path / "play.yml"
    playbook.write_text(yaml.safe_dump([{
        "hosts": "localhost", "connection": "local", "gather_facts": False,
        "vars": {"ansible_python_interpreter": sys.executable, **variables}, "tasks": tasks,
    }]))
    env = {
        **os.environ, "PATH": f"{binary_dir}:{os.environ['PATH']}",
        "ANSIBLE_HOME": str(tmp_path / "ansible"),
        "ANSIBLE_LOCAL_TEMP": str(tmp_path / "local"),
        "ANSIBLE_REMOTE_TEMP": str(tmp_path / "remote"), **extra_env,
    }
    return subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(playbook)], cwd=ROOT, env=env,
        capture_output=True, text=True, check=False, timeout=60,
    )


class SecretHandling(unittest.TestCase):
    def test_tasks_touching_the_secret_are_no_log(self):
        checked = 0
        for name, task in all_tasks():
            if "ansible.builtin.assert" in task or "ansible.builtin.fail" in task:
                continue
            if any(marker in yaml.safe_dump(task) for marker in SECRET_MARKERS):
                checked += 1
                with self.subTest(file=name, task=task.get("name")):
                    self.assertIs(task.get("no_log"), True)
        self.assertGreater(checked, 5)

    def test_calls_with_the_store_token_check_the_certificate(self):
        calls = [task["ansible.builtin.uri"] for _name, task in all_tasks() if "ansible.builtin.uri" in task]
        with_token = [call for call in calls if "X-Vault-Token" in call.get("headers", {})]
        self.assertGreater(len(with_token), 2)
        for call in with_token:
            self.assertIs(call.get("validate_certs", True), True)

    def test_asserts_stay_visible(self):
        for name, task in all_tasks():
            if "ansible.builtin.assert" in task:
                with self.subTest(file=name, task=task.get("name")):
                    self.assertFalse(task.get("no_log"))

    def test_generate_token_is_parsed_without_output_format(self):
        tasks = {t["name"]: t for t in flatten(load_yaml(TASKS / "backup_identity.yml")) if "name" in t}
        argv = tasks["Generate the PVE API token only when it is absent"]["ansible.builtin.command"]["argv"]
        self.assertNotIn("--output-format", argv)

    def test_parse_failure_message_names_the_rotation_and_no_output(self):
        messages = []
        for task in flatten(load_yaml(TASKS / "backup_identity.yml")):
            fail = task.get("ansible.builtin.fail")
            if fail and "could not be parsed" in fail.get("msg", ""):
                messages.append(" ".join(fail["msg"].split()))
        self.assertEqual(messages, [PARSE_FAILURE_MSG])

    def test_existing_token_rotation_hint_is_present(self):
        text = (TASKS / "backup_identity.yml").read_text()
        self.assertIn("proxmox-backup-manager user delete-token {{ proxmox_backup_server_backup_user_id }}", text)

    def test_fingerprint_is_parsed_from_cert_info_and_asserted(self):
        text = (TASKS / "backup_identity.yml").read_text()
        self.assertIn(r"^Fingerprint \(sha256\):", text)
        self.assertIn("^([0-9a-f]{2}:){31}[0-9a-f]{2}$", text)

    def test_acl_lookup_reads_the_ugid_column(self):
        text = (TASKS / "backup_identity_acl.yml").read_text()
        self.assertIn("'ugid'", text)
        self.assertNotIn("'authid'", text)


class PublishGate(unittest.TestCase):
    def test_status_timer_enable_survives_check_mode_on_a_fresh_host(self):
        tasks = load_yaml(TASKS / "status_file.yml")
        unit = next(t for t in tasks if t["name"] == "Install the hourly PBS status timer unit")
        enable = next(t for t in tasks if t["name"] == "Enable the hourly PBS status timer")
        self.assertEqual(unit["register"], "proxmox_backup_server_status_timer_unit")
        self.assertEqual(
            enable["when"], "not ansible_check_mode or not proxmox_backup_server_status_timer_unit.changed"
        )

    def test_identity_include_requires_publish_and_skips_check_mode(self):
        main = load_yaml(TASKS / "main.yml")
        includes = [t for t in main if t.get("ansible.builtin.include_tasks") == "backup_identity.yml"]
        self.assertEqual([task["when"] for task in includes], [
            ["proxmox_backup_server_publish_openbao | bool", "not ansible_check_mode"],
            ["proxmox_backup_server_metrics_openbao_path | length > 0", "not ansible_check_mode"],
        ])

    def test_publish_is_off_by_default(self):
        defaults = load_yaml(ROLE / "defaults" / "main.yml")
        self.assertIs(defaults["proxmox_backup_server_publish_openbao"], False)


class DryRun(unittest.TestCase):
    def test_probes_run_in_check_mode_and_report_no_change(self):
        tasks = tasks_by_name()
        for name in (
            "List the configured datastores",
            "Re-read the datastores after creation",
            "Read existing signatures on the datastore device",
            "Read the datastore filesystem UUID",
        ):
            with self.subTest(task=name):
                self.assertIs(tasks[name]["check_mode"], False)
                self.assertIs(tasks[name]["changed_when"], False)

    def test_re_read_waits_for_a_real_datastore(self):
        tasks = tasks_by_name()
        condition = str(tasks["Re-read the datastores after creation"]["when"])
        self.assertIn("not ansible_check_mode", condition)
        self.assertIn("proxmox_backup_server_datastore_list", condition)

    def test_services_skip_when_the_install_is_only_previewed(self):
        tasks = tasks_by_name()
        self.assertEqual(
            tasks["Install Proxmox Backup Server"]["register"], "proxmox_backup_server_package_install"
        )
        self.assertIn(
            "not (ansible_check_mode and proxmox_backup_server_package_install is changed)",
            str(tasks["Start and enable the Proxmox Backup Server services"]["when"]),
        )


class DatastoreMode(unittest.TestCase):
    def test_empty_device_routes_to_mount_verification(self):
        includes = {
            t["ansible.builtin.include_tasks"]: t.get("when")
            for t in load_yaml(TASKS / "main.yml")
            if "ansible.builtin.include_tasks" in t
        }
        self.assertEqual(
            includes["datastore_mount.yml"],
            "proxmox_backup_server_datastore_device | default('') | length == 0",
        )
        self.assertIn("length > 0", includes["datastore_disk.yml"])

    def test_mount_assertion_requires_a_separate_mount_at_the_path(self):
        asserts = [
            t["ansible.builtin.assert"]["that"]
            for t in load_yaml(TASKS / "datastore_mount.yml")
            if "ansible.builtin.assert" in t
        ]
        self.assertEqual(len(asserts), 1)
        conditions = " ".join(asserts[0])
        self.assertIn("mount_fields[1] == proxmox_backup_server_datastore_path", conditions)
        self.assertIn("mount_fields[0] != (proxmox_backup_server_root_source.stdout | trim)", conditions)

    def test_datastore_create_read_back_keeps_its_retry(self):
        recheck = [
            t for t in flatten(load_yaml(TASKS / "main.yml"))
            if t.get("name") == "Re-read the datastores after creation"
        ]
        self.assertEqual(len(recheck), 1)
        self.assertIn("until", recheck[0])
        self.assertEqual(recheck[0]["retries"], "{{ proxmox_backup_server_datastore_create_retries }}")


def test_empty_datastore_listing_is_retried(tmp_path):
    declaration = next(
        task for task in load_yaml(TASKS / "main.yml")
        if task.get("name") == "Declare the datastore"
    )
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    calls = tmp_path / "calls"
    stub = binary_dir / "proxmox-backup-manager"
    stub.write_text(
        "#!/bin/sh\n"
        'if [ "$2" = create ]; then printf "creation rejected\\n" >&2; exit 17; fi\n'
        'if [ "$2" = list ]; then printf "list\\n" >> "$PBS_LIST_CALLS"; fi\n'
    )
    stub.chmod(0o755)
    result = run_tasks(
        tmp_path, [declaration], {"proxmox_backup_server_datastore_list": {"stdout": "[]"},
                                  "proxmox_backup_server_datastore_name": "backup",
                                  "proxmox_backup_server_datastore_path": "/srv/backup",
                                  "proxmox_backup_server_datastore_create_retries": 2,
                                  "proxmox_backup_server_datastore_create_delay": 0},
        binary_dir, {"PBS_LIST_CALLS": str(calls)},
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0 and "Datastore creation failed." in output, output
    assert "stderr=creation rejected" in output and len(calls.read_text().splitlines()) == 3


def test_acl_for_an_existing_role_stays_unchanged(tmp_path):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    changed = tmp_path / "changed"
    stub = binary_dir / "proxmox-backup-manager"
    stub.write_text('#!/bin/sh\ntouch "$PBS_ACL_CHANGED"\n')
    stub.chmod(0o755)
    entries = [
        {"path": "/datastore/backup", "ugid": "pve@pbs!pve", "roleid": role, "propagate": True}
        for role in ("DatastoreAudit", "DatastoreBackup")
    ]
    variables = {"proxmox_backup_server_acl_list": {"stdout": json.dumps(entries)},
                 "proxmox_backup_server_acl_auth_id": "pve@pbs!pve",
                 "proxmox_backup_server_acl_path": "/datastore/backup",
                 "proxmox_backup_server_acl_role": "DatastoreBackup"}
    results = [run_tasks(tmp_path, load_yaml(TASKS / "backup_identity_acl.yml"), variables,
                         binary_dir, {"PBS_ACL_CHANGED": str(changed)}) for run in range(2)]
    assert all(result.returncode == 0 for result in results), "\n".join(
        result.stdout + result.stderr for result in results
    )
    assert not changed.exists()


@pytest.mark.parametrize(("suite", "served", "accepted"), [
    ("trixie", b"new key", True), ("trixie", b"another key", False), ("forky", b"new key", False),
])
def test_release_key_is_verified_and_follows_the_suite(tmp_path, suite, served, accepted):
    source, installed = tmp_path / "served.gpg", tmp_path / "installed.gpg"
    source.write_bytes(served)
    installed.write_bytes(b"old key")
    tasks = [task for task in load_yaml(TASKS / "main.yml")
             if "ansible.builtin.get_url" in task or "release_key_sha256" in str(task.get("ansible.builtin.assert"))]
    result = run_tasks(tmp_path, tasks, {
        "proxmox_backup_server_release_key_url": source.as_uri(),
        "proxmox_backup_server_keyring_path": str(installed),
        "proxmox_backup_server_release_key_sha256": {"trixie": hashlib.sha256(b"new key").hexdigest()},
        "proxmox_backup_server_repo_suite": suite,
    }, tmp_path, {})
    assert (result.returncode == 0) is accepted, result.stdout + result.stderr
    assert installed.read_bytes() == (b"new key" if accepted else b"old key")


class MaintenanceJobs(unittest.TestCase):
    def test_prune_retention_is_seven_four_six(self):
        defaults = load_yaml(ROLE / "defaults" / "main.yml")
        self.assertEqual(defaults["proxmox_backup_server_prune_keep_daily"], 7)
        self.assertEqual(defaults["proxmox_backup_server_prune_keep_weekly"], 4)
        self.assertEqual(defaults["proxmox_backup_server_prune_keep_monthly"], 6)

    def test_prune_create_and_update_pass_the_retention(self):
        tasks = {t["name"]: t for t in load_yaml(TASKS / "maintenance_jobs.yml") if "name" in t}
        for name in ("Create the PBS prune job", "Update the PBS prune job when its settings differ"):
            with self.subTest(task=name):
                argv = tasks[name]["ansible.builtin.command"]["argv"]
                for flag, var in (
                    ("--keep-daily", "keep_daily"),
                    ("--keep-weekly", "keep_weekly"),
                    ("--keep-monthly", "keep_monthly"),
                ):
                    self.assertEqual(
                        argv[argv.index(flag) + 1],
                        "{{ proxmox_backup_server_prune_%s | string }}" % var,
                    )


class VerifyNew(unittest.TestCase):
    def test_new_snapshots_are_verified_by_default(self):
        defaults = load_yaml(ROLE / "defaults" / "main.yml")
        self.assertIs(defaults["proxmox_backup_server_verify_new"], True)

    def test_the_datastore_update_sets_verify_new_and_skips_check_mode(self):
        tasks = tasks_by_name()
        update = tasks["Set verify-new on the datastore when it differs"]
        argv = update["ansible.builtin.command"]["argv"]
        self.assertEqual(argv[:3], ["proxmox-backup-manager", "datastore", "update"])
        self.assertIn("--verify-new", argv)
        self.assertIn("not ansible_check_mode", update["when"])


if __name__ == "__main__":
    unittest.main()
