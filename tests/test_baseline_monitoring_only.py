"""A host with baseline_monitoring_only gets time, metrics and log forwarding, nothing else."""

from pathlib import Path

import yaml

PLAY = yaml.safe_load((Path(__file__).parents[1] / "playbooks/baseline.yml").read_text())[0]
SWITCH = "not (baseline_monitoring_only | default(false))"


def test_only_monitoring_parts_ignore_the_switch():
    parts = {role["role"].split(".")[-1]: role for role in PLAY["roles"]}
    parts |= {task["ansible.builtin.import_role"]["name"]: task for task in PLAY["tasks"] if "ansible.builtin.import_role" in task}
    always = {name for name, part in parts.items() if SWITCH not in str(part.get("when", ""))}
    assert always == {"ntp", "node_exporter", "syslog_forwarder"}
