from pathlib import Path

import pytest
import yaml

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/sanoid"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


RULES = [task["ansible.builtin.assert"]["that"] for task in TASKS if "ansible.builtin.assert" in task]


@pytest.mark.parametrize("pools, targets, ok", [
    ([], ["tank/replica/data"], False), (["tank"], [], False), (["tank"], ["tank/files"], False),
    (["tank"], ["other/replica/data"], False), ([".*"], ["tank/replica/data"], False),
    (["tank"], ["tank/replica/../data"], False), (["tank"], ["tank/replica/"], False),
    (["tank", "second"], ["tank/replica/data", "second/replica/data"], True),
])
def test_only_declared_replica_targets_are_eligible(pools, targets, ok):
    assert evaluate(RULES[1], sanoid_replica_job_targets=targets, sanoid_replica_pools=pools) == ok


@pytest.mark.parametrize("policy", ["", "unknown", "fast"])
def test_only_defined_templates_can_prune(policy):
    assert evaluate(RULES[0], item=dict(snapshot_template=policy), sanoid_templates={"fast": {}}) == (policy == "fast")
    templates = {"replica_fast": {}}
    assert evaluate(RULES[2], sanoid_replica_templates=templates, sanoid_replica_default_class=policy) == (policy == "fast")
    assert evaluate(RULES[3], sanoid_replica_templates=templates, sanoid_replica_job_class=policy) == (policy == "fast")
