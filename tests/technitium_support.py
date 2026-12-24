"""Read role files and render the expressions in them with Ansible's own templating."""

from pathlib import Path

import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template


ROOT = Path(__file__).resolve().parents[1]


def _tasks_in(items):
    for task in items or []:
        yield task
        for key in ("block", "rescue", "always"):
            yield from _tasks_in(task.get(key))


def _find(relative_path, name):
    tasks = yaml.safe_load((ROOT / relative_path).read_text(encoding="utf-8"))
    task = next((task for task in _tasks_in(tasks) if task.get("name") == name), None)
    assert task is not None, f"task {name!r} not found in {relative_path}"
    return task


def _render(expression, variables, wrap=True):
    templar = Templar(loader=DataLoader())
    templar.available_variables = variables
    return templar.template(trust_as_template("{{ " + expression + " }}" if wrap else expression))


def _all(conditions, variables):
    """Render a `when` or `failed_when` list; Ansible joins the elements with AND."""
    if not isinstance(conditions, list):
        conditions = [conditions]
    return all(c if isinstance(c, bool) else bool(_render(c, variables)) for c in conditions)
