"""Which server is the primary, and what a dry run may read."""

import pytest
from ansible.template import trust_as_template

from technitium_support import _all, _find, _render


BUILD = "roles/technitium_dns/tasks/main/build_records.yml"
RECORDS = "roles/technitium_dns/tasks/main/infra_a_records.yml"
QUERY_LOG = "roles/technitium_dns/tasks/query_log.yml"


@pytest.mark.parametrize(
    ("reply", "fails"),
    [
        # A bad token answers with HTTP 200 and an error status.
        ({"status": 200, "json": {"status": "invalid-token"}}, True),
        ({"status": -1, "json": {}}, True),
        ({"status": 200, "json": {"status": "ok", "response": {"zones": []}}}, False),
    ],
    ids=["invalid-token", "no-answer", "ok"],
)
def test_an_unusable_zone_list_stops_the_run(reply, fails):
    task = _find(BUILD, "FAIL -- the zone list was not usable, so the live zone type is unknown")
    variables = {"technitium_dns_zone_list": reply, "technitium_dns_apply": True}
    variables["_status"] = _render(task["vars"]["_status"], variables, wrap=False)
    assert _all(task["when"], variables) is fails


def test_a_local_model_host_needs_an_address(monkeypatch):
    task = _find("roles/technitium_dns/tasks/main/validate_and_auth.yml",
                 "Assert a locally-named heavy-tier serving host has an address to publish")
    monkeypatch.delenv("LLM_LARGE_RUNNER_HOST", raising=False)
    named = {"llm_large_serving_host": "model-host", "llm_large_serving_ip": ""}
    check = task["ansible.builtin.assert"]["that"]
    assert _all(task["when"], named) and not _all(check, named)
    assert _all(check, {**named, "llm_large_serving_ip": "192.0.2.10"})
    assert not _all(task["when"], {"llm_large_serving_host": ""})
    monkeypatch.setenv("LLM_LARGE_RUNNER_HOST", "models.example.net")
    assert not _all(task["when"], named)


@pytest.mark.parametrize(
    ("role_map", "guess", "guessed_secondaries", "secondaries"),
    [
        ([("192.0.2.2", "primary")], "192.0.2.4", ["192.0.2.3", "192.0.2.2"], ["192.0.2.3"]),
        ([("192.0.2.2", "primary"), ("192.0.2.3", "secondary")], "192.0.2.4",
         ["192.0.2.3", "192.0.2.2"], ["192.0.2.3"]),
        ([("192.0.2.2", "primary")], "192.0.2.2", [], []),
        ([("192.0.2.2", "primary")], "192.0.2.4", ["192.0.2.2"], []),
        ([], "192.0.2.2", ["192.0.2.3"], ["192.0.2.3"]),
    ],
    ids=["wrong-guess", "live-secondary", "single", "only-the-primary-listed", "first-start"],
)
def test_the_primary_is_never_its_own_secondary(role_map, guess, guessed_secondaries, secondaries):
    task = _find(BUILD, "Re-derive primary/secondary addresses from the live roles")
    variables = {
        "technitium_dns_role_map": [{"ip": ip, "role": role} for ip, role in role_map],
        "technitium_dns_primary_ip": guess,
        "technitium_dns_secondary_ips": guessed_secondaries,
        **{name: trust_as_template(value) for name, value in task["vars"].items()},
    }
    facts = task["ansible.builtin.set_fact"]
    assert _render(facts["technitium_dns_primary_ip"], variables, wrap=False) == "192.0.2.2"
    assert _render(facts["technitium_dns_secondary_ips"], variables, wrap=False) == secondaries


@pytest.mark.parametrize(
    ("path", "name"),
    [
        (BUILD, "Read this node's live zone type (authoritative over any heuristic)"),
        (BUILD, "Check if DNS zone exists"),
        ("roles/technitium_dns/tasks/main/validate_and_auth.yml",
         "Authenticate to this node's Technitium API (per-host session token)"),
        (RECORDS, "Get existing records of the zone"),
        (RECORDS, "Look up retired guest A records"),
        ("roles/technitium_dns/tasks/main/live_records.yml", "Get existing records of the parent zone"),
        ("roles/technitium_dns/tasks/main/read_soa_serial.yml", "Read this node's zone SOA serial"),
        (QUERY_LOG, "List installed DNS apps"),
        (QUERY_LOG, "Re-read the DNS app list after install or update"),
        (QUERY_LOG, "Read the live Log Exporter app config"),
        ("roles/technitium_install/tasks/main.yml", "Try login with default password"),
        ("roles/technitium_install/tasks/main.yml", "Verify login with configured password"),
        ("roles/technitium_install/tasks/main.yml", "Read the installed Technitium version marker"),
        ("roles/technitium_install/tasks/main.yml", "Read the frameworks the active muxer can resolve"),
        ("roles/technitium_install/tasks/main.yml", "Verify Technitium DNS is healthy"),
        ("roles/technitium_install/tasks/upgrade.yml", "Wait for Technitium after the build restart"),
    ],
)
def test_reads_run_in_a_dry_run_and_never_report_a_change(path, name):
    task = _find(path, name)
    assert task["check_mode"] is False
    assert task.get("changed_when", False) is False


@pytest.mark.parametrize(
    "name",
    [
        "Re-read the DNS app list after install or update",
        "Require the Log Exporter app to have actually loaded",
        "Read the live Log Exporter app config",
        "Compute the desired Log Exporter config (app config + our syslog block)",
    ],
)
def test_a_dry_run_skips_the_app_steps_when_the_app_is_missing(name):
    variables = {
        "technitium_dns_apply": True, "ansible_check_mode": True, "technitium_dns_query_log_app_installed": False,
        "technitium_dns_query_log_live_config_result": {"json": {"status": "ok"}},
    }
    condition = _find(QUERY_LOG, name)["when"]
    assert not _all(condition, variables)


@pytest.mark.parametrize(
    ("path", "name", "unit"),
    [
        ("roles/technitium_dns/tasks/apex_health_check.yml", "Enable the apex health-check timer",
         "technitium_dns_apex_timer_unit_file"),
        ("roles/technitium_dns/handlers/main.yml", "Restart apex health timer", "technitium_dns_apex_timer_unit_file"),
        ("roles/technitium_install/tasks/main.yml", "Try login with default password",
         "technitium_install_dns_unit_file"),
        ("roles/technitium_install/tasks/main.yml", "Verify login with configured password",
         "technitium_install_dns_unit_file"),
        ("roles/technitium_install/tasks/main.yml", "Verify Technitium DNS is healthy",
         "technitium_install_dns_unit_file"),
        ("roles/technitium_install/tasks/upgrade.yml", "Enable and restart Technitium DNS for the changed build",
         "technitium_install_dns_unit_file"),
    ],
)
def test_a_first_dry_run_skips_what_needs_the_missing_unit(path, name, unit):
    condition = _find(path, name)["when"]
    condition = condition if isinstance(condition, list) else [condition]
    gate = f"not ansible_check_mode or {unit}.stat.exists"
    assert gate in condition
    assert not _all(gate, {"ansible_check_mode": True, unit: {"stat": {"exists": False}}})
