"""Contract checks for caller inputs and controller-side NixOS rebuilds."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles" / "nixos_deploy"


def _load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_nixos_deploy_requires_caller_inputs_and_preserves_controller_rebuild():
    options = _load(ROLE / "meta" / "argument_specs.yml")["argument_specs"]["main"]["options"]
    defaults = _load(ROLE / "defaults" / "main.yml")
    tasks = _load(ROLE / "tasks" / "main.yml")

    required_inputs = {
        "nixos_deploy_flake_ref",
        "nixos_deploy_host_attr",
        "nixos_deploy_target",
    }
    assert set(options) == required_inputs | {
        "nixos_deploy_action",
        "nixos_deploy_extra_args",
        "nixos_deploy_timeout",
    }
    for name in required_inputs:
        assert options[name]["type"] == "str"
        assert options[name]["required"] is True
        assert "default" not in options[name]
        assert name not in defaults

    assert defaults == {
        "nixos_deploy_action": "switch",
        "nixos_deploy_extra_args": [],
        "nixos_deploy_timeout": 3600,
    }
    deploy = tasks[1]
    argv = deploy["ansible.builtin.command"]["argv"]
    assert "nixos_deploy_flake_ref ~ '#nixosConfigurations.' ~ nixos_deploy_host_attr" in argv
    assert "nixos_deploy_action" in argv
    assert "nixos_deploy_target" in argv
    assert "nixos_deploy_extra_args" in argv
    assert deploy["delegate_to"] == "localhost"
    assert deploy["become"] is False
    assert deploy["vars"]["ansible_become"] is False
    assert deploy["run_once"] is False
    assert deploy["timeout"] == "{{ nixos_deploy_timeout }}"
    assert "activating the configuration" in deploy["changed_when"]
    assert "switching to system configuration" in deploy["changed_when"]
