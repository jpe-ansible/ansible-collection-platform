from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/sanoid"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))
DEFAULTS = yaml.safe_load((ROLE / "defaults/main.yml").read_text(encoding="utf-8"))


RULES = [task["ansible.builtin.assert"]["that"] for task in TASKS if "ansible.builtin.assert" in task]


@pytest.mark.parametrize("pools, targets, ok", [
    ([], ["tank/replica/data"], False), (["tank"], [], False), (["tank"], ["tank/files"], False),
    (["tank"], ["other/replica/data"], False), ([".*"], ["tank/replica/data"], False),
    (["tank"], ["tank/replica/../data"], False), (["tank"], ["tank/replica/"], False),
    (["tank", "second"], ["tank/replica/data", "second/replica/data"], True),
])
def test_only_declared_replica_targets_are_eligible(pools, targets, ok):
    assert evaluate(
        RULES[1], sanoid_replica_job_targets=targets, sanoid_replica_pools=pools,
        sanoid_replica_additional_roots=DEFAULTS["sanoid_replica_additional_roots"],
    ) == ok


def test_additional_replica_root_allows_targets_below_it():
    assert evaluate(
        RULES[1], sanoid_replica_job_targets=["bulk/object/dataset"],
        sanoid_replica_pools=["bulk"], sanoid_replica_additional_roots=["bulk/object"],
    )


def test_invalid_additional_root_is_refused():
    assert not evaluate(
        RULES[1], sanoid_replica_job_targets=["bulk/replica/host/dataset"],
        sanoid_replica_pools=["bulk"], sanoid_replica_additional_roots=["bulk/./object"],
    )


def test_target_outside_declared_roots_is_refused_with_its_path():
    target = "bulk/archive/dataset"
    target_task = next(task for task in TASKS if task.get("name") == "Validate replica retention targets")
    assertion = target_task["ansible.builtin.assert"]
    assert not evaluate(
        assertion["that"], sanoid_replica_job_targets=[target], sanoid_replica_pools=["bulk"],
        sanoid_replica_additional_roots=["bulk/object"],
    )
    fail_message = Templar(loader=DataLoader(), variables={"sanoid_replica_job_targets": [target]}).template(
        trust_as_template(assertion["fail_msg"])
    )
    assert target in fail_message


def test_additional_roots_default_to_none_and_keep_existing_pool_targets():
    assert DEFAULTS["sanoid_replica_additional_roots"] == []
    assert evaluate(
        RULES[1], sanoid_replica_job_targets=["bulk/replica/host/dataset"],
        sanoid_replica_pools=["bulk"],
        sanoid_replica_additional_roots=DEFAULTS["sanoid_replica_additional_roots"],
    )


@pytest.mark.parametrize("policy", ["", "unknown", "fast"])
def test_only_defined_templates_can_prune(policy):
    assert evaluate(RULES[0], item=dict(snapshot_template=policy), sanoid_templates={"fast": {}}) == (policy == "fast")
    templates = {"replica_fast": {}}
    assert evaluate(RULES[2], sanoid_replica_templates=templates, sanoid_replica_default_class=policy) == (policy == "fast")
    assert evaluate(RULES[3], sanoid_replica_templates=templates, sanoid_replica_job_class=policy) == (policy == "fast")
