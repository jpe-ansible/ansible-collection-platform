from pathlib import Path

import subprocess

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/sqlite_standby"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


JOB = dict(name="fixture", source_host="source.example", source_path="/data/live.db", archive_path="/srv/archive/copy.db",
           tables=[dict(name="events", key="id")])


@pytest.mark.parametrize("change", [
    {}, {"name": ""}, {"source_host": ""}, {"source_path": ""}, {"archive_path": "/"},
    {"archive_path": "/data/../"}, {"archive_path": ""}, {"tables": []}, {"tables": [dict(name="events", key="*")]},
])
def test_job_requires_an_explicit_archive_and_source(change):
    assert evaluate(TASKS[0]["ansible.builtin.assert"]["that"], item=JOB | change) == (change == {})


@pytest.mark.parametrize("enabled, jobs, run, expected", [
    (True, [JOB], True, True), (False, [JOB], True, False), (True, [], True, False), (True, [JOB], False, False),
])
def test_immediate_run_requires_explicit_opt_in_and_jobs(enabled, jobs, run, expected):
    assert evaluate(TASKS[-1]["when"], sqlite_standby_enabled=enabled, sqlite_standby_jobs=jobs,
                    sqlite_standby_run_now=run, ansible_facts={"virtualization_type": "kvm"}) == expected


def test_rendered_sync_program_is_valid_bash():
    values = yaml.safe_load((ROLE / "defaults/main.yml").read_text(encoding="utf-8"))
    values["sqlite_standby_jobs"] = [JOB]
    source = (ROLE / "templates/sqlite-standby-sync.sh.j2").read_text(encoding="utf-8")
    script = Templar(loader=DataLoader(), variables=values).template(trust_as_template(source))
    subprocess.run(["bash", "-n"], input=script, text=True, check=True)
    assert '"events:id"' in script
