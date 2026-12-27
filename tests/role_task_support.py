"""Shared readers for role tests."""

from pathlib import Path

from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template


REPO = Path(__file__).resolve().parents[1]


def evaluate(checks, **variables):
    """Evaluate the role's conditions without running any target commands."""
    templar = Templar(loader=DataLoader(), variables=variables)
    if isinstance(checks, str):
        checks = [checks]
    return all(templar.evaluate_conditional(trust_as_template(check)) for check in checks)


def _tasks_in(value):
    if isinstance(value, list):
        for item in value:
            yield from _tasks_in(item)
    elif isinstance(value, dict):
        if "name" in value:
            yield value
        for key in ("block", "rescue", "always"):
            if key in value:
                yield from _tasks_in(value[key])
