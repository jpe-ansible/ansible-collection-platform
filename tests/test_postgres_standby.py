from pathlib import Path

import subprocess

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/postgres_standby"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


JOB = dict(name="fixture", source_host="source.example", source_dir="/data", archive_dir="/srv/archive")


@pytest.mark.parametrize("change", [
    {}, {"name": ""}, {"source_host": ""}, {"source_dir": ""}, {"archive_dir": "/"},
    {"archive_dir": "/data/../"}, {"archive_dir": ""},
])
def test_job_requires_an_explicit_archive_and_source(change):
    job = JOB | change
    assert evaluate(TASKS[0]["ansible.builtin.assert"]["that"], item=job, postgres_standby_jobs=[job]) == (change == {})


@pytest.mark.parametrize("archive_dir, accepted", [
    ("/srv/other", True), ("/srv/archive", False), ("/srv//archive/", False),
])
def test_each_job_has_its_own_archive(archive_dir, accepted):
    jobs = [JOB, JOB | {"name": "second", "archive_dir": archive_dir}]
    assert evaluate(TASKS[0]["ansible.builtin.assert"]["that"], item=JOB, postgres_standby_jobs=jobs) == accepted


@pytest.mark.parametrize("enabled, jobs, run, expected", [
    (True, [JOB], True, True), (False, [JOB], True, False), (True, [], True, False), (True, [JOB], False, False),
])
def test_immediate_run_requires_explicit_opt_in_and_jobs(enabled, jobs, run, expected):
    assert evaluate(TASKS[-1]["when"], postgres_standby_enabled=enabled, postgres_standby_jobs=jobs,
                    postgres_standby_run_now=run, ansible_facts={"virtualization_type": "kvm"}) == expected


@pytest.mark.parametrize("missing", ["name", "bucket", "access_key", "secret_key"])
def test_incomplete_upload_targets_are_refused(missing):
    target = dict(name="STORE", bucket="fixture", access_key="fixture", secret_key="fixture")
    assert TASKS[1]["no_log"]
    assert evaluate(TASKS[1]["ansible.builtin.assert"]["that"], item=target)
    del target[missing]
    assert not evaluate(TASKS[1]["ansible.builtin.assert"]["that"], item=target)


def test_empty_job_list_disables_the_timer():
    stop = TASKS[-2]
    assert evaluate(stop["when"], postgres_standby_enabled=True, postgres_standby_jobs=[],
                    postgres_standby_timer_unit={"stat": {"exists": True}}, ansible_facts={"virtualization_type": "kvm"})
    assert stop["ansible.builtin.systemd_service"]["enabled"] is False


def test_rendered_sync_program_is_valid_bash():
    values = yaml.safe_load((ROLE / "defaults/main.yml").read_text(encoding="utf-8"))
    values["postgres_standby_jobs"] = [JOB]
    values["postgres_standby_s3_targets"] = [dict(name="STORE", bucket="fixture")]
    source = (ROLE / "templates/postgres-standby-sync.sh.j2").read_text(encoding="utf-8")
    script = Templar(loader=DataLoader(), variables=values).template(trust_as_template(source))
    subprocess.run(["bash", "-n"], input=script, text=True, check=True)
    assert "s3://fixture/$name/" in script
