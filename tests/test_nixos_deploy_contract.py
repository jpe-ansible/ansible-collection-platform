"""Contract checks for caller inputs and controller-side NixOS rebuilds."""

import json
import os
import subprocess
from pathlib import Path

import pytest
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
        "nixos_deploy_ssh_options",
        "nixos_deploy_timeout",
    }
    for name in required_inputs:
        assert options[name]["type"] == "str"
        assert options[name]["required"] is True
        assert "default" not in options[name]
        assert name not in defaults

    del defaults["nixos_deploy_ssh_options"]
    assert defaults == {
        "nixos_deploy_action": "switch",
        "nixos_deploy_extra_args": [],
        "nixos_deploy_timeout": 840,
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


@pytest.mark.parametrize(
    ("key", "common_args", "received"),
    [
        ("/run/job/id", "-o StrictHostKeyChecking=yes", "-i /run/job/id -o StrictHostKeyChecking=yes"),
        ("", "", "unset"),
    ],
)
def test_nixos_rebuild_gets_the_ssh_login_of_the_job(tmp_path, key, common_args, received):
    nix = tmp_path / "nix"
    nix.write_text(f'#!/bin/sh\nprintf %s "${{NIX_SSHOPTS-unset}}" > {tmp_path}/received\n', encoding="utf-8")
    nix.chmod(0o755)
    playbook = tmp_path / "play.yml"
    playbook.write_text(json.dumps([{
        "hosts": "guest",
        "gather_facts": False,
        "vars": {
            "ansible_ssh_private_key_file": key,
            "nixos_deploy_flake_ref": "github:example/flake",
            "nixos_deploy_host_attr": "guest",
            "nixos_deploy_target": "root@guest.example.test",
        },
        "roles": [str(ROLE)],
    }]), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "NIX_SSHOPTS"}
    run = subprocess.run(
        ["ansible-playbook", "-i", "guest,", str(playbook)],
        cwd=ROOT, capture_output=True, text=True, check=False, timeout=60,
        env={**env, "ANSIBLE_SSH_COMMON_ARGS": common_args, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert (tmp_path / "received").read_text(encoding="utf-8") == received
