"""The Log Exporter re-save runs on drift, or on the one-shot force input."""

from pathlib import Path

import pytest
import yaml
from jinja2 import Environment, StrictUndefined

TASKS = Path(__file__).resolve().parents[1] / "roles/technitium_dns/tasks/query_log.yml"
DEFAULTS = (
    Path(__file__).resolve().parents[1]
    / "roles/technitium_dns/defaults/main/03-forwarders-and-query-log.yml"
)
TASK_NAME = "Configure Log Exporter syslog export (drift-gated)"

EQUAL_CONFIGS = {"syslog": {"address": "syslog.example.net", "port": 522}}


def _ansible_bool(value):
    # Ansible's `| bool` coercion for the value types the condition sees here
    # (the default feeds a real bool; an extra -e feed can hand over a str).
    if isinstance(value, str):
        return value.strip().lower() in ("true", "yes", "on", "1")
    return bool(value)


def _configure_task():
    tasks = yaml.safe_load(TASKS.read_text(encoding="utf-8"))
    return next(task for task in tasks if task.get("name") == TASK_NAME)


def _task_runs(when, **variables):
    # Ansible ANDs the when-list items, rendering each as a standalone Jinja
    # template. Rendering the role's own expression strings — not a rewritten
    # copy — is what keeps this test honest when the condition moves.
    env = Environment(undefined=StrictUndefined)
    env.filters["bool"] = _ansible_bool
    for condition in when:
        rendered = str(env.from_string("{{ " + condition + " }}").render(**variables)).strip().lower()
        assert rendered in ("true", "false"), f"unexpected condition result {rendered!r}: {condition}"
        if rendered != "true":
            return False
    return True


def test_force_set_defaults_to_false():
    defaults = yaml.safe_load(DEFAULTS.read_text(encoding="utf-8"))
    assert defaults["technitium_dns_query_log_force_set"] is False


FORCED = {"technitium_dns_query_log_force_set": True}


@pytest.mark.parametrize(
    ("overrides", "runs"),
    [
        pytest.param({}, False, id="equal-configs"),
        pytest.param(FORCED, True, id="forced"),
        pytest.param({"technitium_dns_query_log_desired_config": {"syslog": {"port": 523}}}, True, id="drift"),
        pytest.param({"technitium_dns_apply": False, **FORCED}, False, id="apply-off"),
        pytest.param({"ansible_check_mode": True, **FORCED}, False, id="check-mode"),
    ],
)
def test_the_re_save_runs_on_drift_or_force_and_never_past_the_apply_or_check_mode_gates(overrides, runs):
    variables = {
        "ansible_check_mode": False,
        "technitium_dns_apply": True,
        "technitium_dns_query_log_desired_config": EQUAL_CONFIGS,
        "technitium_dns_query_log_live_config": EQUAL_CONFIGS,
        "technitium_dns_query_log_force_set": False,
        **overrides,
    }
    assert _task_runs(_configure_task()["when"], **variables) is runs


def test_the_re_save_keeps_no_log():
    assert _configure_task().get("no_log") is True
