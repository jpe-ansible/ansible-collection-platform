"""Read the canned-policy map once before the bucket/role loop."""

import os

import pytest

from test_object_storage_repair_paths import _run_role_task


def test_policy_list_is_requested_once_for_four_bucket_role_pairs(tmp_path):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    curl = binary_dir / "curl"
    curl.write_text(
        '#!/bin/sh\necho $* >> "$CURL_LOG"\n'  # unquoted: the line break in -w becomes a space, one line per call
        'case "$*" in *list-canned-policies*) printf "{}\\n200";; *) printf "\\n200";; esac\n'
    )
    curl.chmod(0o755)
    netrc = tmp_path / "netrc"
    netrc.write_text("machine 127.0.0.1 login fixture password fixture\n")
    calls = tmp_path / "curl-calls"
    buckets = ("fixture-a", "fixture-b")
    credentials = {
        bucket: {
            role: {"access_key": f"{bucket}-{role}", "secret_key": f"secret-{bucket}-{role}"}
            for role in ("ro", "rw")
        }
        for bucket in buckets
    }
    result = _run_role_task(
        tmp_path,
        "iam_provision.yml",
        {
            "object_storage_endpoint": "http://127.0.0.1:1",
            "object_storage_region": "us-east-1",
            "object_storage_iam_netrc_path": str(netrc),
            "object_storage_default_buckets": [{"name": bucket} for bucket in buckets],
            "object_storage_bucket_credentials": credentials,
        },
        check=True,
        extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}", "CURL_LOG": str(calls)},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    call_lines = calls.read_text().splitlines()
    list_calls = [call for call in call_lines if "list-canned-policies" in call]
    assert len(list_calls) == 1, result.stdout + result.stderr + str(call_lines)
    assert "?bucket=" not in list_calls[0]
    assert "/rustfs/admin/v3/list-canned-policies" in list_calls[0]
    assert {"--connect-timeout", "5", "--max-time", "30"} <= set(list_calls[0].split())
    assert all(
        f"would write the bucket-scoped policy, create or update the user, and attach the policy for {bucket}/{role}"
        in result.stdout
        for bucket in buckets
        for role in ("ro", "rw")
    )


@pytest.mark.parametrize(
    ("response", "exit_code"),
    [("printf '{}\\n200'", 7), ("printf 'not-json\\n200'", 0)],
    ids=["curl-error", "invalid-json"],
)
def test_failed_or_unreadable_policy_list_stops_before_pair_writes(tmp_path, response, exit_code):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    curl = binary_dir / "curl"
    curl.write_text(f'#!/bin/sh\necho $* >> "$CURL_LOG"\n{response}\nexit {exit_code}\n')
    curl.chmod(0o755)
    netrc = tmp_path / "netrc"
    netrc.write_text("machine 127.0.0.1 login fixture password fixture\n")
    calls = tmp_path / "curl-calls"
    result = _run_role_task(
        tmp_path,
        "iam_provision.yml",
        {
            "object_storage_endpoint": "http://127.0.0.1:1",
            "object_storage_region": "us-east-1",
            "object_storage_iam_netrc_path": str(netrc),
            "object_storage_default_buckets": [{"name": "fixture"}],
            "object_storage_bucket_credentials": {
                "fixture": {"ro": {"access_key": "fixture", "secret_key": "fixture"}}
            },
        },
        check=True,
        extra_env={"PATH": f"{binary_dir}:{os.environ['PATH']}", "CURL_LOG": str(calls)},
    )
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert len(calls.read_text().splitlines()) == 1
    assert "list-canned-policies" in calls.read_text()
    assert "would write the bucket-scoped policy" not in output
