"""Run object-storage repair paths against local stand-ins."""

import json
import os
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def json_server():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps(self.server.payload).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server
    server.shutdown()
    thread.join(timeout=5)
    server.server_close()


def _run_role_task(tmp_path, tasks_from, variables, *, check=False, extra_env=None, start_at=None):
    playbook = tmp_path / "play.yml"
    playbook.write_text(json.dumps([{
        "hosts": "localhost", "connection": "local", "gather_facts": False,
        "vars": {"ansible_python_interpreter": sys.executable, **variables},
        "tasks": [{"ansible.builtin.include_role": {"name": "object_storage", "tasks_from": tasks_from}}],
    }]))
    environment = {**os.environ, "ANSIBLE_ROLES_PATH": str(ROOT / "roles"),
                   "ANSIBLE_LOCAL_TEMP": str(tmp_path / "local"), "ANSIBLE_REMOTE_TEMP": str(tmp_path / "remote"),
                   "OBJECT_STORAGE_ROOT_USER": "fixture-user", "OBJECT_STORAGE_ROOT_PASSWORD": "fixture-only"}
    environment.update(extra_env or {})
    command = ["ansible-playbook", "-i", "localhost,", str(playbook)]
    if check:
        command.append("--check")
    if start_at:
        command.extend(["--start-at-task", start_at])
    return subprocess.run(command, cwd=ROOT, env=environment, capture_output=True, text=True, timeout=45)


@pytest.mark.parametrize(
    ("policy", "changed"),
    [
        ({"fixture-ro": {"Statement": [{"Effect": "Allow", "Action": ["s3:ListBucket", "s3:GetObject"],
                                         "Resource": ["arn:aws:s3:::fixture/*", "arn:aws:s3:::fixture"]}]}}, False),
        ({"fixture-ro": {"Statement": [{"Effect": "Allow", "Action": ["s3:GetObject", "s3:ListBucket"],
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
    aws.write_text("#!/bin/sh\nif [ \"$4\" = get-bucket-policy ]; then printf 'An error occurred (%s) when calling the GetBucketPolicy operation: fixture-only\\n' \"$FIXTURE_ERROR\" >&2; exit 1; fi\nexit 0\n")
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
    curl.write_text('#!/bin/sh\nprintf "%s %s %s %s\\n" "$2" "$3" "$4" "$5" >> "$CURL_LOG"\ncase "$*" in *list-canned-policies*) printf "{}\\n200";; *) printf "\\n200";; esac\n')
    curl.chmod(0o755)
    netrc = tmp_path / "netrc"
    netrc.write_text("machine 127.0.0.1 login fixture password fixture\n")
    calls = tmp_path / "curl-calls"
    result = _run_role_task(tmp_path, "iam_provision_bucket_role.yml", {
        "object_storage_endpoint": "http://127.0.0.1:1", "object_storage_region": "us-east-1",
        "object_storage_iam_bucket": "fixture", "object_storage_iam_role": "ro",
        "object_storage_iam_netrc_path": str(netrc),
        "object_storage_bucket_credentials": {"fixture": {"ro": {"access_key": "fixture", "secret_key": "fixture"}}},
        "object_storage_iam_policy_actions": {"ro": ["s3:GetObject"]},
    }, extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}", "CURL_LOG": str(calls)})
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(calls.read_text().splitlines()) == 4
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
