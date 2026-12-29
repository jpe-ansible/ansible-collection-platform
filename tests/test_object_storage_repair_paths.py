"""Run object-storage repair paths against local stand-ins."""

import hashlib
import json
import os
import re
import subprocess
import sys
import threading
from functools import partial
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def json_server():
    class Handler(BaseHTTPRequestHandler):
        def _reply(self, payload):
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.server.calls.append(("GET", self.path, self.headers.get("X-Vault-Token")))
            self._reply(self.server.payload)

        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.calls = []
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server
    server.shutdown()
    thread.join(timeout=5)
    server.server_close()


def _run_role_task(tmp_path, tasks_from, variables, *, check=False, extra_env=None, task_modules=None, host="localhost",
                   become=False, play_connection="local"):
    playbook = tmp_path / "play.yml"
    tasks = ([task for parent in yaml.safe_load((ROOT / "roles/object_storage/tasks" / tasks_from).read_text())
              for task in parent.get("block", [parent])
              if any(module in task for module in task_modules)] if task_modules else
             [{"ansible.builtin.include_role": {"name": "object_storage", "tasks_from": tasks_from}}])
    play = {
        "hosts": host, "gather_facts": False, "become": become,
        "vars": {"ansible_python_interpreter": sys.executable, **variables},
        "tasks": tasks,
    }
    if play_connection:
        play["connection"] = play_connection
    playbook.write_text(json.dumps([play]))
    environment = {**os.environ, "ANSIBLE_ROLES_PATH": str(ROOT / "roles"),
                   "ANSIBLE_LOCAL_TEMP": str(tmp_path / "local"), "ANSIBLE_REMOTE_TEMP": str(tmp_path / "remote"),
                   "OBJECT_STORAGE_ROOT_USER": "fixture-user", "OBJECT_STORAGE_ROOT_PASSWORD": "fixture-only"}
    environment.update(extra_env or {})
    command = ["ansible-playbook", "-i", f"{host},", str(playbook)]
    if check:
        command.append("--check")
    return subprocess.run(command, cwd=ROOT, env=environment, capture_output=True, text=True, timeout=45, check=False)


@pytest.mark.parametrize(
    ("policy", "changed"),
    [
        ({"fixture-ro": {"Statement": [
            {"Effect": "Allow", "Action": ["s3:ListBucket", "s3:GetObject"],
             "Resource": ["arn:aws:s3:::fixture/*", "arn:aws:s3:::fixture"]}]}}, False),
        ({"fixture-ro": {"Statement": [
            {"Effect": "Allow", "Action": ["s3:GetObject", "s3:ListBucket"],
             "Resource": ["arn:aws:s3:::fixture", "arn:aws:s3:::fixture/*"]},
            {"Effect": "Allow", "Action": ["s3:DeleteObject"], "Resource": ["*"]}]}}, True),
        ({"fixture-ro": {"Statement": []}}, True),
        ({}, True),
    ],
    ids=["one-statement-reordered", "second-statement", "empty-statements", "no-policy"],
)
def test_policy_comparison_requires_exactly_one_statement(tmp_path, json_server, policy, changed):
    json_server.payload = policy
    netrc = tmp_path / "netrc"
    netrc.write_text("machine 127.0.0.1 login fixture password fixture\n")
    result = _run_role_task(tmp_path, "iam_provision_bucket_role.yml", {
        "object_storage_endpoint": f"http://127.0.0.1:{json_server.server_port}",
        "object_storage_region": "us-east-1", "object_storage_iam_bucket": "fixture",
        "object_storage_iam_role": "ro", "object_storage_iam_netrc_path": str(netrc),
        "object_storage_iam_list_policies": policy,
        "object_storage_bucket_credentials": {"fixture": {"ro": {"access_key": "fixture", "secret_key": "fixture"}}},
        "object_storage_iam_policy_actions": {"ro": ["s3:GetObject", "s3:ListBucket"]},
    }, check=True)
    assert result.returncode == 0, result.stdout + result.stderr
    recap = re.search(r"changed=(\d+)", result.stdout)
    assert recap and (int(recap.group(1)) > 0) is changed, result.stdout + result.stderr


@pytest.mark.parametrize(
    ("error", "check", "succeeds", "reported"),
    [("NoSuchBucketPolicy", True, True, ""), ("NoSuchBucket", True, True, ""),
     ("NoSuchBucket", False, False, "NoSuchBucket"), ("AccessDenied", False, False, "AccessDenied")],
)
def test_bucket_policy_read_accepts_only_absent_responses(tmp_path, error, check, succeeds, reported):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    aws = binary_dir / "aws"
    aws.write_text("#!/bin/sh\nif [ \"$4\" = get-bucket-policy ]; then\n"
                   "printf 'An error occurred (%s) when calling the GetBucketPolicy operation: fixture-only\\n' \"$FIXTURE_ERROR\" >&2\n"
                   "exit 1; fi\nexit 0\n")
    aws.chmod(0o755)
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    result = _run_role_task(tmp_path, "buckets.yml", {
        "object_storage_default_buckets": [{"name": "fixture", "policy": "download"}],
        "object_storage_config_dir": str(config_dir), "object_storage_endpoint": "http://127.0.0.1:1",
    }, check=check, extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}", "FIXTURE_ERROR": error},
    )
    output = result.stdout + result.stderr
    assert (result.returncode == 0) is succeeds, output
    assert reported in output and "fixture-only" not in output


def test_policy_curl_calls_have_connection_and_total_timeouts(tmp_path):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    curl = binary_dir / "curl"
    curl.write_text('#!/bin/sh\nprintf "%s %s %s %s\\n" "$2" "$3" "$4" "$5" >> "$CURL_LOG"\nprintf "\\n200"\n')
    curl.chmod(0o755)
    netrc = tmp_path / "netrc"
    netrc.write_text("machine 127.0.0.1 login fixture password fixture\n")
    calls = tmp_path / "curl-calls"
    result = _run_role_task(tmp_path, "iam_provision_bucket_role.yml", {
        "object_storage_endpoint": "http://127.0.0.1:1", "object_storage_region": "us-east-1",
        "object_storage_iam_bucket": "fixture", "object_storage_iam_role": "ro",
        "object_storage_iam_netrc_path": str(netrc), "object_storage_iam_list_policies": {},
        "object_storage_bucket_credentials": {"fixture": {"ro": {"access_key": "fixture", "secret_key": "fixture"}}},
        "object_storage_iam_policy_actions": {"ro": ["s3:GetObject"]},
    }, extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}", "CURL_LOG": str(calls)})
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(calls.read_text().splitlines()) == 3
    assert all({"--connect-timeout", "5", "--max-time", "30"} <= set(call.split())
               for call in calls.read_text().splitlines())


def test_first_check_without_netrc_reports_the_provision_plan(tmp_path):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    curl = binary_dir / "curl"
    curl.write_text('#!/bin/sh\ntouch "$CURL_CALLED"\n[ -f "$EXPECTED_NETRC" ] || exit 1\nprintf "{}\\n200"\n')
    curl.chmod(0o755)
    netrc = tmp_path / "missing-netrc"
    marker = tmp_path / "curl-called"
    result = _run_role_task(tmp_path, "iam_provision.yml", {
        "object_storage_iam_netrc_path": str(netrc),
        "object_storage_bucket_credentials": {"fixture": {"ro": {"access_key": "fixture", "secret_key": "fixture"}}},
    }, check=True, extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}",
                              "CURL_CALLED": str(marker), "EXPECTED_NETRC": str(netrc)})
    assert result.returncode == 0, result.stdout + result.stderr
    assert "would write the root netrc file" in result.stdout and not netrc.exists() and not marker.exists()


@pytest.fixture
def artifact_server(tmp_path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(tmp_path)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server
    server.shutdown()
    thread.join(timeout=5)
    server.server_close()


def _aws_stub(tmp_path):
    binary_dir, log = tmp_path / "bin", tmp_path / "uploads"
    binary_dir.mkdir()
    aws = binary_dir / "aws"
    aws.write_text('#!/bin/sh\nif [ "$4" = head-object ]; then echo 404 >&2; exit 1; fi\nprintf "%s\\n" "$*" >> "$AWS_LOG"\n')
    aws.chmod(0o755)
    return binary_dir, log


@pytest.mark.parametrize(("check", "valid_checksum"), [(False, True), (False, False), (True, True)])
def test_plain_url_sidecar_checksum_order_and_check_mode(tmp_path, artifact_server, check, valid_checksum):
    artifact = b"fixture artifact"
    digest = hashlib.sha256(artifact).hexdigest() if valid_checksum else "0" * 64
    (tmp_path / "source.bin").write_bytes(artifact)
    (tmp_path / "source.bin.sha256").write_text(f"{digest}  source.bin\n")
    binary_dir, log = _aws_stub(tmp_path)
    host = f"mirror-{tmp_path.name}"
    result = _run_role_task(tmp_path, "infra_mirrors.yml", {
        "object_storage_endpoint": "http://127.0.0.1:1",
        "object_storage_infra_mirrors": [{
            "name": host, "bucket": "mirror", "key": "fixture/artifact.tgz", "sidecar": "sha256",
            "url": f"http://127.0.0.1:{artifact_server.server_port}/source.bin"}],
    }, check=check, host=host, extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}", "AWS_LOG": str(log)})
    output = result.stdout + result.stderr
    if check:
        assert result.returncode == 0 and f"would upload {host} to mirror/fixture/artifact.tgz.sha256" in output
        assert f"would upload {host} to mirror/fixture/artifact.tgz" in output and not log.exists()
        assert all(not Path(path).exists() for path in (f"/tmp/object-storage-mirror-{host}-{host}",
                                                        f"/tmp/object-storage-mirror-{host}-{host}.sha256",
                                                        f"/tmp/object-storage-mirror-{host}",
                                                        f"/tmp/object-storage-mirror-{host}.sha256"))
    elif valid_checksum:
        uploads = log.read_text().splitlines()
        assert result.returncode == 0, output
        assert len(uploads) == 2 and uploads[0].endswith("s3://mirror/fixture/artifact.tgz.sha256")
        assert uploads[1].endswith("s3://mirror/fixture/artifact.tgz")
    else:
        assert result.returncode != 0 and not log.exists(), output


@pytest.mark.parametrize(
    ("tasks_from", "task_modules", "variables", "extra_env", "message", "expected", "secret"),
    [
        ("iam.yml", ("ansible.builtin.set_fact", "ansible.builtin.assert"),
         {"object_storage_iam_bao_addr": "http://127.0.0.1:1", "object_storage_iam_legacy_buckets": [],
          "object_storage_iam_roles": ["ro"], "object_storage_default_buckets": [{"name": "fixture", "iam_roles": ["ro"]}],
          "tofu_data": {"ingress": [{"name": "s3", "hostname": "s3-fixture", "sso": False}]},
          "proxmox_domain": "example.test", "object_storage_iam_arrangement_role_id": "",
          "object_storage_iam_arrangement_secret_id": "fixture-secret"},
         {"BAO_TOKEN": "fixture-token"}, "Missing required input(s):",
         "object_storage_iam_arrangement_role_id", "fixture-secret"),
        ("offsite.yml", ("ansible.builtin.set_fact", "ansible.builtin.assert"),
         {"object_storage_offsite_buckets": [], "object_storage_offsite_bao_addr": "",
          "object_storage_offsite_bao_role_id": "", "object_storage_offsite_bao_secret_id": "fixture-secret"},
         {}, "Missing required input(s):", "object_storage_offsite_bao_addr", "fixture-secret"),
        ("offsite.yml", ("ansible.builtin.set_fact", "ansible.builtin.assert"),
         {"object_storage_offsite_buckets": [], "object_storage_offsite_owner_managed": [],
          "object_storage_offsite_bao_addr": "http://fixture", "object_storage_offsite_bao_role_id": "fixture-role",
          "object_storage_offsite_bao_secret_id": "fixture-secret", "object_storage_offsite_secret_fields": ["RW_APP_KEY"],
          "object_storage_offsite_secrets": {"results": [{
              "item": {"name": "fixture"},
              "json": {"data": {"data": {"RW_KEY_ID": "fixture-secret", "RW_APP_KEY": ""}}}}]}},
         {}, "Missing offsite credential field(s):", "fixture/RW_APP_KEY", "fixture-secret"),
    ],
)
def test_credential_failures_name_missing_fields_only(
    tmp_path, tasks_from, task_modules, variables, extra_env, message, expected, secret
):
    result = _run_role_task(tmp_path, tasks_from, variables, task_modules=task_modules, extra_env=extra_env)
    output = result.stdout + result.stderr
    assert result.returncode != 0 and message in output and expected in output and secret not in output, output


@pytest.fixture
def vault_login_standin(tmp_path):
    collections = tmp_path / "collections"
    module = collections / "ansible_collections/community/hashi_vault/plugins/modules/vault_login.py"
    module.parent.mkdir(parents=True)
    module.write_text(
        'from ansible.module_utils.basic import AnsibleModule\n'
        'module = AnsibleModule(argument_spec={"url": {}, "auth_method": {}, "role_id": {}, "secret_id": {}, "validate_certs": {}})\n'
        'module.exit_json(changed=False, login={"auth": {"client_token": "fixture-token"}})\n'
    )
    return collections


def test_offsite_secret_reads_use_local_task_connection(tmp_path, json_server, vault_login_standin):
    json_server.payload = {"data": {"data": {"RW_KEY_ID": "fixture-key", "RW_APP_KEY": "fixture-secret"}}}
    result = _run_role_task(tmp_path, "offsite.yml", {
        "object_storage_offsite_bao_addr": f"http://127.0.0.1:{json_server.server_port}",
        "object_storage_offsite_bao_role_id": "fixture-role", "object_storage_offsite_bao_secret_id": "fixture-secret",
        "object_storage_offsite_buckets": [{"name": "fixture", "secret_path": "secret/data/fixture"}],
        "ansible_become": True,
    }, extra_env={"ANSIBLE_COLLECTIONS_PATHS": str(vault_login_standin)},
        task_modules=("community.hashi_vault.vault_login", "ansible.builtin.uri"), become=True, play_connection="ssh")
    assert result.returncode == 0, result.stdout + result.stderr
    assert json_server.calls == [("GET", "/v1/secret/data/fixture", "fixture-token")]


def test_empty_infra_mirror_default_skips_local_upload_check(tmp_path):
    binary_dir, log = tmp_path / "bin", tmp_path / "aws-calls"
    binary_dir.mkdir()
    aws = binary_dir / "aws"
    aws.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$AWS_LOG"\nexit 0\n')
    aws.chmod(0o755)
    result = _run_role_task(tmp_path, "infra_mirrors.yml", {"cribl_version": "fixture-version"}, host="fixture",
                            extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}", "AWS_LOG": str(log)})
    assert result.returncode == 0, result.stdout + result.stderr
    assert not log.exists()
