"""A dump counts only after it was read in full; a failed database keeps its old dumps."""

import os
import subprocess
from pathlib import Path

import pytest
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

TEMPLATE = Path(__file__).resolve().parents[1] / "roles/postgres/templates/pg-backup.sh.j2"
OLD = "20200101T000000Z.dump"


@pytest.mark.parametrize("broken", ["pg_dump", "pg_restore"])
def test_failed_database_keeps_its_old_dump_and_ends_the_job_red(tmp_path, broken):
    backups = tmp_path / "backups"
    backups.mkdir()
    for name in ("bad", "good"):
        old = backups / f"{name}-{OLD}"
        old.write_text(name)
        os.utime(old, (0, 0))
    # Each stand-in fails for the database "bad" when it is the broken one; pg_dump leaves a part of its file behind.
    tools = {
        "pg_dump": 'for a do case $a in --dbname=*) db=${a#*=};; --file=*) echo "$db" > "${a#*=}";; esac; done',
        "pg_restore": 'for db do :; done; db=$(cat "$db")',
    }
    for tool, body in tools.items():
        path = tmp_path / tool
        path.write_text(f'#!/bin/sh\n{body}\n[ "$db" != bad ] || [ {tool} != {broken} ]\n')
        path.chmod(0o755)
    script = Templar(loader=DataLoader(), variables={
        "ansible_managed": "",
        "postgres_backup_dir": str(backups),
        "postgres_backup_retention_days": 7,
        "postgres_managed_databases_effective": [{"name": "bad"}, {"name": "good"}],
    }).template(trust_as_template(TEMPLATE.read_text(encoding="utf-8")))
    run = subprocess.run(
        ["bash"], input=script, env={"PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"},
        capture_output=True, text=True, check=False, timeout=30,
    )
    names = sorted(path.name for path in backups.iterdir())
    assert run.returncode == 1, run.stderr
    assert names[0] == f"bad-{OLD}"
    assert len(names) == 2 and names[1].startswith("good-") and names[1] != f"good-{OLD}", names
