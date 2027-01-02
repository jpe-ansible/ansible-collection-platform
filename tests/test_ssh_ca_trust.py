from pathlib import Path

import pytest
import yaml
from ansible.template import trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/ssh_ca_trust"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))
INPUT_CHECKS = yaml.safe_load((ROLE / "tasks/validate.yml").read_text(encoding="utf-8"))


def tasks(filename):
    return yaml.safe_load((ROLE / f"tasks/{filename}.yml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("key, value", [
    ("rollout_enabled", False), ("ca_fingerprint", ""), ("bao_addr", ""), ("mount", ""), ("principals", {}),
    ("vm_principals", {}), ("lxc_principals", {}), ("lxc_exec_timeout", 0), ("host_admin_user", ""),
    ("host_admin_user", "root"), ("host_admin_user", "deploy"), ("host_admin_guest_tags", ["selected"]),
    ("host_cert_role", ""), ("host_cert_domain", ""), ("host_cert_fqdn", ""), ("host_cert_bao_token", ""),
    ("host_cert_renew_before", "45"), ("host_cert_renew_before", "45d"), ("allow_users", ["deploy", "../root"]),
])
def test_refuse_incomplete_trust_before_writing(key, value):
    logins = {"deploy": ["automation"]}
    inputs = dict(rollout_enabled=True, ca_fingerprint="pin", bao_addr="fixture", mount="ca", principals=logins,
                  manage_lxc=True, manage_vms=True, vm_principals=logins, lxc_principals=logins, lxc_exec_timeout=60,
                  host_admin_user="admin", host_admin_guest_tags=[], host_admin_principals=[], allow_users=[],
                  host_cert_enabled=True, host_cert_domain="example.test", host_cert_fqdn="fixture.example.test",
                  host_cert_role="fixture", host_cert_bao_token="fixture", host_cert_renew_before="45d")
    inputs[key] = value
    assert evaluate(INPUT_CHECKS[0]["ansible.builtin.assert"]["that"], **{f"ssh_ca_trust_{k}": v for k, v in inputs.items()}) == (value == "45d")


@pytest.mark.parametrize("name, allowed", [("admin", True), ("", True), (".", False), ("../root", False)])
def test_the_host_admin_is_a_single_filename_without_guest_management(name, allowed):
    check, = [c for c in INPUT_CHECKS[0]["ansible.builtin.assert"]["that"] if "ssh_ca_trust_allow_users" in c]
    assert evaluate(check, ssh_ca_trust_allow_users=[], ssh_ca_trust_host_admin_user=name) == allowed


@pytest.mark.parametrize("kind, login, allowed", [
    ("kvm", "deploy", True), ("kvm", "root", False), ("kvm", None, False), ("lxc", "root", True),
])
def test_allow_users_never_locks_out_the_connection(kind, login, allowed):
    check = next(t for t in INPUT_CHECKS if t["name"].startswith("Refuse an AllowUsers list"))
    variables = {"ssh_ca_trust_enabled": True, "ssh_ca_trust_allow_users": ["deploy"], "ansible_facts": {"virtualization_type": kind}}
    if login:
        variables["ansible_user"] = login
    refused = evaluate(check["when"], **variables) and not evaluate(check["ansible.builtin.assert"]["that"], **variables)
    assert refused != allowed


@pytest.mark.parametrize("pin", ["", "SHA256:fixture"])
def test_a_rollout_needs_a_pin(pin):
    check = next(t for t in INPUT_CHECKS if t["name"].startswith("Require a pinned authority"))
    assert evaluate(check["when"], ssh_ca_trust_rollout_enabled=True)
    assert evaluate(check["ansible.builtin.assert"]["that"], ssh_ca_trust_ca_fingerprint=pin) == bool(pin)


@pytest.mark.parametrize("user, principals", [
    ("../root", ["automation"]), ("root", []), ("root", "automation"), ("root", ["a\nb"]), ("root", ["automation"]),
])
def test_logins_require_a_single_filename_and_explicit_principals(user, principals):
    allowed = evaluate(INPUT_CHECKS[1]["ansible.builtin.assert"]["that"], item={"key": user, "value": principals})
    assert allowed == (user == "root" and principals == ["automation"])


def test_recovery_key_clock_and_pin_precede_trust_changes():
    clock, recovery, pin = [next(t for t in TASKS if t["name"].startswith(prefix))
                            for prefix in ("Assert the host clock", "Assert a static recovery", "Verify the fetched")]
    assert not evaluate(clock["block"][0]["until"], ssh_ca_trust_ntp={"stdout": "no"})
    assert "ansible.builtin.fail" in clock["rescue"][0]
    assert evaluate(recovery["failed_when"], ssh_ca_trust_static_keys={"stdout": "0"})
    assert not evaluate(pin["ansible.builtin.assert"]["that"], ssh_ca_trust_fetched_fp={"stdout": "different"}, ssh_ca_trust_ca_fingerprint="pin")
    assert TASKS.index(clock) < TASKS.index(recovery) < TASKS.index(pin) < next(i for i, t in enumerate(TASKS) if "ansible.builtin.copy" in t)


def test_a_new_ssh_server_starts_only_after_its_configuration_is_proven():
    install = tasks("container")[0]["ansible.builtin.apt"]
    order = [next(i for i, t in enumerate(TASKS) if t["name"].startswith(prefix))
             for prefix in ("Verify the fetched", "Write the per-user", "Prepare the SSH server", "Install the sshd CA",
                            "Assert the effective sshd", "Start the SSH server", "Read the service states",
                            "Load the proven configuration")]
    assert install["policy_rc_d"] == 101 and order == sorted(order)


@pytest.mark.parametrize("target", ["host_cert", "lxc_host_cert", "vm_host_cert"])
def test_only_controller_can_send_signing_token(target):
    signing, = [t for t in tasks(target) if "ansible.builtin.uri" in t]
    assert signing["no_log"] and signing["delegate_to"] == "localhost" and not signing["become"]
    assert signing["ansible.builtin.uri"]["follow_redirects"] == "none"
    assert not signing["ansible.builtin.uri"]["use_proxy"]


@pytest.mark.parametrize("missing", [
    "trustedusercakeys ca", "authorizedprincipalsfile principals/%u", "hostcertificate cert",
    "passwordauthentication no", "kbdinteractiveauthentication no", "kexalgorithms first,second",
    "ciphers aes128-ctr", "macs hmac-sha1", "forcecommand /bin/false", "allowusers deploy", "allowusers intruder", "",
])
def test_effective_configuration_refuses_missing_or_overridden_directives(missing):
    lines = ["trustedusercakeys ca", "authorizedprincipalsfile principals/%u", "hostcertificate cert",
             "passwordauthentication no", "kbdinteractiveauthentication no", "kexalgorithms first,second", "forcecommand none",
             "allowusers root", "allowusers deploy"]
    if missing in lines:
        lines.remove(missing)
    elif missing:
        lines.append(missing)
    guard = next(t for t in TASKS if t["name"].startswith("Assert the effective sshd"))
    assert evaluate(guard["ansible.builtin.assert"]["that"], ssh_ca_trust_effective={"stdout": "\n".join(lines), "stdout_lines": lines},
                    ssh_ca_trust_ca_file="ca", ssh_ca_trust_principals_dir="principals", ssh_ca_trust_host_cert_enabled=True,
                    ssh_ca_trust_host_cert_path="cert", ssh_ca_trust_kex_enabled=True, ssh_ca_trust_kex_subset=["first", "second"],
                    ssh_ca_trust_allow_users=["deploy", "root"], ansible_check_mode=False) == (not missing)


@pytest.mark.parametrize("name, kernel, rc, output", [
    ("other", "linux", 0, '{"exitcode": 0}'), ("debian", "", 0, '{"exitcode": 0}'),
    ("debian", "linux", 1, ""), ("debian", "linux", 0, "{}"), ("debian", "linux", 0, '{"exitcode": 0}'),
])
def test_guest_push_requires_confirmed_os_and_successful_exec(name, kernel, rc, output):
    allowed = evaluate(tasks("vm_guest")[-1]["when"], ssh_ca_trust_vm_osinfo={"kernel-release": kernel}, ssh_ca_trust_vm_os_name=name,
                       ssh_ca_trust_vm_guest_exec={"rc": rc, "stdout": output})
    assert allowed == (name == "debian" and kernel == "linux" and rc == 0 and output == '{"exitcode": 0}')


def test_check_mode_never_writes_or_rolls_back_vm_files():
    for task in tasks("vm_file"):
        if "failed_when" in task:
            assert not evaluate(task["when"], ssh_ca_trust_vm_file_needs_write=True, ssh_ca_trust_vm_file_present=True, ansible_check_mode=True)
    transaction = next(t for t in tasks("vm_push") if "rescue" in t)
    assert not evaluate(transaction["rescue"][0]["when"], ansible_check_mode=True)
    assert "ansible.builtin.fail" in transaction["rescue"][1]


@pytest.mark.parametrize("probe, timeouts, allowed", [({}, [], False), ({"1": "prior"}, ["1"], False), ({"1": "prior"}, [], True)])
def test_push_requires_a_complete_probe_and_no_install_timeout(probe, timeouts, allowed):
    assert evaluate(tasks("lxc_push")[0]["when"], ssh_ca_trust_host_cert_enabled=True, item="1",
                    ssh_ca_trust_lxc_host_cert_pre_fp=probe, ssh_ca_trust_lxc_install_timeout_ctids=timeouts) == allowed


@pytest.mark.parametrize("name, token", [("", "fixture"), ("fixture", ""), ("fixture", "fixture")])
def test_vm_signing_requires_a_node_supplied_name_and_controller_token(name, token):
    assert evaluate(tasks("vm_host_cert")[1]["ansible.builtin.assert"]["that"], ssh_ca_trust_vm_host_cert_name=name,
                    ssh_ca_trust_host_cert_bao_token=token) == bool(name and token)


@pytest.mark.parametrize("marker", ["", "error", "PRESENT:644:root:root", "MISSING"])
def test_vm_files_need_a_recognized_state_before_replacement(marker):
    assert evaluate(tasks("vm_file")[1]["ansible.builtin.assert"]["that"],
                    ssh_ca_trust_vm_file_read={"stdout": '{"out-data": "' + marker + '"}'}) == marker.startswith(("PRESENT:", "MISSING"))


@pytest.mark.parametrize("covered, complete", [(["101", "102"], True), (["101"], False)])
def test_a_required_vm_without_trust_fails_the_run(covered, complete):
    check = tasks("vm")[-1]
    missing = check["vars"]["ssh_ca_trust_vm_missing"].strip().removeprefix("{{").removesuffix("}}")
    assert evaluate(
        check["ansible.builtin.assert"]["that"].replace("ssh_ca_trust_vm_missing", f"({missing})"),
        ssh_ca_trust_vm_running={"stdout_lines": ["101", "102", "900"]},
        ssh_ca_trust_vm_inventory_ids=["101", "102", "103"],
        ssh_ca_trust_vm_covered=covered,
    ) == complete


@pytest.mark.parametrize("kind, distribution, state, reloads", [
    ("kvm", "Debian", None, True), ("docker", "Debian", None, False),
    ("lxc", "Debian", "running", True), ("lxc", "Debian", "stopped", False), ("lxc", "NixOS", "running", True),
])
def test_a_reload_never_starts_sshd_in_a_container(kind, distribution, state, reloads):
    reload = yaml.safe_load((ROLE / "handlers/main.yml").read_text(encoding="utf-8"))[0]
    service = "sshd" if distribution == "NixOS" else "ssh"
    facts = {"virtualization_type": kind, "distribution": distribution,
             "services": {f"{service}.service": {"state": state}} if state else {}}
    assert evaluate(reload["when"], ansible_facts=facts,
                    ssh_ca_trust_service=trust_as_template(reload["vars"]["ssh_ca_trust_service"])) == reloads


@pytest.mark.parametrize("services, reported", [
    ({}, True), ({"ssh.service": "stopped"}, True), ({"ssh.service": "running"}, False),
    ({"sshd.service": "running"}, False), ({"cron.service": "running"}, True),
])
def test_a_container_without_a_running_ssh_service_is_reported(services, reported):
    report = next(t for t in TASKS if t["name"] == "Report a container without a running SSH service")
    facts = {"virtualization_type": "lxc",
             "services": {name: {"name": name, "state": state} for name, state in services.items()}}
    assert evaluate(report["when"], ssh_ca_trust_enabled=True, ansible_facts=facts) == reported


@pytest.mark.parametrize("check_mode, installed_now, reads", [(True, True, False), (True, False, True), (False, True, True)])
def test_a_check_run_reads_no_kex_from_an_absent_client(check_mode, installed_now, reads):
    kex = [t for t in TASKS if t["name"].startswith(("Read the KEX", "Assert the supported KEX"))]
    assert len(kex) == 2
    for task in kex:
        assert evaluate(task["when"], ssh_ca_trust_enabled=True, ssh_ca_trust_kex_enabled=True,
                        ansible_facts={"virtualization_type": "lxc"}, ansible_check_mode=check_mode,
                        ssh_ca_trust_server={"changed": installed_now}) == reads
