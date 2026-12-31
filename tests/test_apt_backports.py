"""Only binaries of the listed Debian sources follow the guest's backports suite."""

import jinja2
import pytest
import yaml

from role_task_support import REPO, evaluate

ROLE = REPO / "roles/apt_backports"
TASK = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))[0]
CHECK, SOURCES, PIN, REMOVE = TASK["block"]


def test_pin_follows_the_guest_release():
    assert evaluate(TASK["when"], ansible_facts={"distribution": "Debian", "distribution_major_version": "13"})
    assert not evaluate(TASK["when"], ansible_facts={"distribution": "Debian", "distribution_major_version": "suite/sid"})
    assert not evaluate(TASK["when"], ansible_facts={"distribution": "Ubuntu", "distribution_major_version": "24"})
    pin = jinja2.Template(PIN["ansible.builtin.copy"]["content"])
    assert pin.render(apt_backports_packages=["git", "foo-bar"], ansible_facts={"distribution_release": "suite"}) == (
        "Package: src:git src:foo-bar\nPin: release n=suite-backports\nPin-Priority: 500"
    )


@pytest.mark.parametrize("packages", [[], ["git"]])
def test_empty_list_removes_only_the_preference(packages):
    for task in (SOURCES, PIN):
        assert evaluate(task["when"], apt_backports_packages=packages) == bool(packages)
    assert evaluate(REMOVE["when"], apt_backports_packages=packages) == (not packages)
    assert REMOVE["ansible.builtin.file"]["state"] == "absent"
    assert REMOVE["ansible.builtin.file"]["path"] == PIN["ansible.builtin.copy"]["dest"]


@pytest.mark.parametrize("name, accepted", [("git", True), ("git *", False), ("git\n", False), ("-git", False)])
def test_source_names(name, accepted):
    assert CHECK["loop"] == "{{ apt_backports_packages }}"
    assert evaluate(CHECK["ansible.builtin.assert"]["that"], item=name) == accepted
