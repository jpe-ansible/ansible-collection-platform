"""The role adds every database consumer before it computes the databases it manages."""

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def _load(relative: str):
    return yaml.safe_load((ROOT / relative).read_text(encoding="utf-8"))


def test_effective_databases_are_computed_after_consumers_are_added():
    tasks = _load("roles/postgres/tasks/main/database_consumers.yml")
    consumers_added = next(
        index
        for index, task in enumerate(tasks)
        if task.get("name") == "Add each catalog consumer to the effective managed database list"
    )
    effective_computed = next(
        index
        for index, task in enumerate(tasks)
        if task.get("name") == "Compute effective managed databases after resolving consumers"
    )

    assert effective_computed > consumers_added
