from pathlib import Path

import jinja2
import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/syncoid"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))
UNDECLARED_TASKS = yaml.safe_load((ROLE / "tasks/undeclared_datasets.yml").read_text(encoding="utf-8"))


REPLICA = "tank/replica/source/volume"
FILES = ("retired_datasets", "aborted_receives", "retired_snapshots")


def tasks(name):
    return yaml.safe_load((ROLE / f"tasks/{name}.yml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("action", FILES)
@pytest.mark.parametrize("path", [
    REPLICA, "tank/backups/x", "tank/databases", "tank/replica/source/*", "tank/replica/../backups",
    "tank/replica/source/a b", "tank/replica/source", REPLICA + "@unexpected", "other/replica/source/volume",
    REPLICA + "/", REPLICA + "\n", REPLICA + "/%recv",
])
def test_only_named_objects_in_the_selected_pool(action, path):
    value = path + "@manual" if action == "retired_snapshots" else path
    rules = tasks(action)[0]["ansible.builtin.assert"]["that"]
    roots = {"syncoid_retired_dataset_roots": ["tank/replica"]}
    assert evaluate(rules, item=value, syncoid_replica_pool="tank", syncoid_jobs=[], **roots) == (path in (REPLICA, "tank/replica/source"))
    assert not evaluate(rules, item=value, syncoid_replica_pool="", syncoid_jobs=[], **roots)


@pytest.mark.parametrize("roots, path, allowed", [
    (["tank/object", "tank/files"], "tank/object/volume", True),
    (["tank/object", "tank/files"], "tank/files/volume", True),
    (["tank/object", "tank/files"], "tank/object", False),
    (["tank/object", "tank/files"], "tank/objects/volume", False),
    (["tank/object", "tank/files"], "tank/guests/volume", False),
    (["tank/object", "tank/files"], REPLICA, False),
    (["tank/object", "tank/files"], "tank/object/../guests", False),
    (["tank/object", "tank/files"], "tank/object/*", False),
    (["tank/object", "tank/files"], "tank/object/volume@manual", False),
    (["tank/object", "tank/files"], "tank/object/target", False),
    (["tank"], "tank/guests/volume", False),
    (["rpool/data"], "rpool/data/volume", False),
    (["tank/object", "rpool/data"], "tank/object/volume", False),
    (["tank2/object"], "tank2/object/volume", False),
    (["tank/object", "tank"], "tank/guests/volume", False),
    ([], "tank/object/volume", False),
])
def test_retires_only_named_datasets_below_a_declared_root(roots, path, allowed):
    rules = tasks("retired_datasets")[0]["ansible.builtin.assert"]["that"]
    jobs = [{"target": "tank/object/target"}]
    assert evaluate(rules, item=path, syncoid_replica_pool="tank", syncoid_jobs=jobs, syncoid_retired_dataset_roots=roots) == allowed


@pytest.mark.parametrize("suffix", ["", "@autosnap_2026-11-01_00:00:01_daily", "@__base__", "@a*b", "@a b", "@a@b",
                                    "@a%b", "@a,b", "@manual\n"])
def test_refuses_missing_or_automatic_or_ambiguous_snapshots(suffix):
    rules = tasks("retired_snapshots")[0]["ansible.builtin.assert"]["that"]
    assert not evaluate(rules, item=REPLICA + suffix, syncoid_replica_pool="tank")


@pytest.mark.parametrize("action, command", [
    ("aborted_receives", ["zfs", "receive", "-A"]), ("retired_snapshots", ["zfs", "destroy"]),
])
def test_only_present_objects_can_be_changed_after_a_check_mode_probe(action, command):
    steps = tasks(action)
    probe, mutation = steps[1], steps[-1]
    assert probe["check_mode"] is False and "check_mode" not in mutation
    assert mutation["ansible.builtin.command"]["argv"] == command + ["{{ item.item }}"]
    results = [dict(rc=0, stdout="present"), dict(rc=1, stdout=""), dict(skipped=True)]
    if action == "aborted_receives":
        assert probe["ansible.builtin.command"]["argv"][:6] == ["zfs", "get", "-H", "-o", "value", "receive_resume_token"]
        results.extend([dict(rc=0, stdout="-"), dict(rc=0, stdout="")])
    templar = Templar(loader=DataLoader(), variables={probe["register"]: {"results": results}})
    assert templar.template(trust_as_template(mutation["loop"])) == results[:1]


def test_retirement_is_opt_in_and_receives_are_processed_before_snapshots():
    defaults = yaml.safe_load((ROLE / "defaults/main.yml").read_text(encoding="utf-8"))
    for key in ("retired_replica_datasets", "retired_replica_snapshots", "aborted_replica_receives"):
        assert defaults["syncoid_" + key] == []
    imports = {step["ansible.builtin.import_tasks"]: step["tags"] for step in TASKS if "ansible.builtin.import_tasks" in step}
    assert list(imports)[-4:-1] == [key + ".yml" for key in FILES]
    for action in FILES[1:]:
        tag = "syncoid_" + action
        assert imports[action + ".yml"] == ["syncoid", tag]
        assert len([task for file in (ROLE / "tasks").glob("*.yml") for task in tasks(file.stem) if tag in task.get("tags", [])]) == 1


def test_discovery_does_not_assume_an_empty_replication_list_on_error():
    assert not evaluate(tasks("pvesr_guests")[1]["ansible.builtin.assert"]["that"], syncoid_pvesr_jobs_raw={"rc": 1})


@pytest.mark.parametrize("role", ["sanoid", "syncoid"])
def test_jobs_can_use_guest_ids_discovered_by_the_role(role):
    role_path = ROLE.parent / role
    role_tasks = yaml.safe_load((role_path / "tasks/main.yml").read_text(encoding="utf-8"))
    spec = yaml.safe_load((role_path / "meta/argument_specs.yml").read_text(encoding="utf-8"))
    options = spec["argument_specs"]["main"]["options"]
    assert "syncoid_jobs" not in options
    if role == "syncoid":
        assert role_tasks[0]["ansible.builtin.import_tasks"] == "pvesr_guests.yml"
    else:
        assert role_tasks[0]["ansible.builtin.include_role"]["tasks_from"] == "pvesr_guests.yml"

    expression = (
        "{{ [{'name': 'guest-' ~ (syncoid_pvesr_guest_ids[0] | string), "
        "'source': 'source:pool/guest-' ~ (syncoid_pvesr_guest_ids[0] | string), "
        "'target': 'tank/replica/guest-' ~ (syncoid_pvesr_guest_ids[0] | string)}] }}"
    )
    jobs = Templar(loader=DataLoader(), variables={"syncoid_pvesr_guest_ids": [101]}).template(
        trust_as_template(expression)
    )
    assert jobs == [{"name": "guest-101", "source": "source:pool/guest-101", "target": "tank/replica/guest-101"}]


@pytest.mark.parametrize("change", [{"name": ""}, {"source": ""}, {"target": ""}, {"target": "tank/../volume"}, {"source": REPLICA}])
def test_incomplete_or_self_targeting_job_is_refused(change):
    job = dict(name="fixture", source="remote:tank/source", target=REPLICA)
    assert not evaluate(TASKS[1]["ansible.builtin.assert"]["that"], item=job | change)


@pytest.mark.parametrize("dataset, bucket, depth", [
    (REPLICA, "test", 5), ("", "test", 5), ("tank//volume", "test", 5), (REPLICA, "", 5), (REPLICA, "*", 5), (REPLICA, "test", 0),
])
def test_restore_requires_a_literal_target(dataset, bucket, depth):
    assert evaluate(TASKS[2]["ansible.builtin.assert"]["that"], syncoid_restore_check_dataset=dataset,
                    syncoid_restore_check_bucket=bucket, syncoid_restore_check_search_depth=depth) == (dataset == REPLICA and bucket == "test" and depth == 5)


def test_undeclared_replica_fails_with_its_name():
    root = "tank/replica"
    undeclared = "tank/replica/unclaimed"
    check = UNDECLARED_TASKS[1]
    declared = yaml.safe_load(jinja2.Template(check["vars"]["syncoid_declared_replicas"]).render(
        syncoid_jobs=[], syncoid_retired_replica_datasets=[], syncoid_kept_replica_datasets=[]
    ))
    names = yaml.safe_load(jinja2.Template(check["vars"]["syncoid_undeclared_replicas"]).render(
        syncoid_replica_root=root, syncoid_declared_replicas=declared,
        syncoid_replica_datasets={"stdout_lines": [root, undeclared]},
    ))
    message = jinja2.Template(check["ansible.builtin.assert"]["fail_msg"]).render(syncoid_undeclared_replicas=names)
    assert not evaluate(check["ansible.builtin.assert"]["that"], syncoid_undeclared_replicas=names)
    assert undeclared in message


def test_declared_retired_and_kept_replica_subtrees_pass():
    root = "tank/replica"
    job, retired, kept = (f"{root}/{name}" for name in ("job", "retired", "kept"))
    check = UNDECLARED_TASKS[1]
    jobs = [{"target": job}]
    retired_datasets = [retired]
    kept_datasets = [kept]
    declared = yaml.safe_load(jinja2.Template(check["vars"]["syncoid_declared_replicas"]).render(
        syncoid_jobs=jobs, syncoid_retired_replica_datasets=retired_datasets,
        syncoid_kept_replica_datasets=kept_datasets,
    ))
    names = yaml.safe_load(jinja2.Template(check["vars"]["syncoid_undeclared_replicas"]).render(
        syncoid_replica_root=root, syncoid_declared_replicas=declared,
        syncoid_replica_datasets={"stdout_lines": [root, job, job + "/child", retired, retired + "/child", kept, kept + "/child"]},
    ))
    assert evaluate(check["ansible.builtin.assert"]["that"], syncoid_undeclared_replicas=names)
    imports = [step["ansible.builtin.import_tasks"] for step in TASKS if "ansible.builtin.import_tasks" in step]
    assert imports.index("undeclared_datasets.yml") > imports.index("pvesr_guests.yml")


def test_empty_replica_root_skips_the_read_and_assertion():
    defaults = yaml.safe_load((ROLE / "defaults/main.yml").read_text(encoding="utf-8"))
    assert defaults["syncoid_replica_root"] == ""
    assert defaults["syncoid_kept_replica_datasets"] == []
    variables = {"syncoid_enabled": True, "syncoid_replica_root": "", "ansible_facts": {"virtualization_type": "kvm"}}
    assert not evaluate(UNDECLARED_TASKS[0]["when"], **variables)
    assert not evaluate(UNDECLARED_TASKS[1]["when"], **variables)


def test_retirement_refuses_an_active_target_before_destroying_anything():
    retirement = tasks("retired_datasets")
    check = retirement[0]
    assert not evaluate(check["ansible.builtin.assert"]["that"], item=REPLICA, syncoid_replica_pool="tank",
                        syncoid_jobs=[{"target": REPLICA}], syncoid_retired_dataset_roots=["tank/replica"])
    assert check["name"].startswith("Refuse")
    assert retirement[1]["name"] == "Destroy each present retired replica dataset"
