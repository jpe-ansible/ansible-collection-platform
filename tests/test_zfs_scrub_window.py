from pathlib import Path

import pytest
import yaml

from role_task_support import evaluate


ROLE = Path(__file__).resolve().parents[1] / "roles/zfs_scrub_window"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("pools", [[], [""], ["tank", "../bad"], ["-a"], ["bad;exit"], ["tank", "pool-2"]])
def test_only_explicit_pools_can_receive_scrub_units(pools):
    checks = TASKS[0]["ansible.builtin.assert"]["that"]
    assert evaluate(checks, zfs_scrub_window_pools=pools) == (pools == ["tank", "pool-2"])


@pytest.mark.parametrize("active, orphan", [(["tank"], False), (["other"], True), ([], True)])
def test_orphan_cleanup_respects_active_pool_names(active, orphan):
    cleanup = [task for task in TASKS if "zfs_scrub_window_active_pools" in str(task.get("when"))]
    assert len(cleanup) == 2
    for task in cleanup:
        timer = {"path": "/etc/systemd/system/zfs-scrub-pause-tank.timer"}
        item = [timer, ".service"] if "ansible.builtin.file" in task else timer
        assert evaluate(task["when"], item=item, ansible_facts={}, zfs_scrub_window_active_pools=active) == orphan
