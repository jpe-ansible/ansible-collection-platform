"""The Docker repository is one deb822 source carrying the values of the one-line form."""

import jinja2
import yaml

from role_task_support import REPO

TASKS = yaml.safe_load(
    (REPO / "roles/docker_engine/tasks/main.yml").read_text(encoding="utf-8")
)
REPOSITORY = next(
    task for task in TASKS if task["name"] == "Add Docker repository"
)["ansible.builtin.deb822_repository"]
PREREQUISITES = next(
    task for task in TASKS if task["name"] == "Install Docker prerequisites"
)["ansible.builtin.apt"]["name"]
KEYRING = next(
    task for task in TASKS if task["name"] == "Add Docker GPG key"
)["ansible.builtin.get_url"]["dest"]
FACTS = {
    "docker_engine_distro": "debian",
    "docker_engine_arch": "amd64",
    "ansible_facts": {"distribution_release": "trixie"},
}


def _rendered(values):
    return [jinja2.Template(value).render(**FACTS) for value in values]


def test_the_docker_source_carries_the_address_suite_component_and_architecture():
    assert _rendered(REPOSITORY["uris"]) == ["https://download.docker.com/linux/debian"]
    assert _rendered(REPOSITORY["suites"]) == ["trixie"]
    assert _rendered(REPOSITORY["components"]) == ["stable"]
    assert _rendered(REPOSITORY["architectures"]) == ["amd64"]
    assert REPOSITORY["signed_by"] == KEYRING == "/etc/apt/keyrings/docker.asc"


def test_the_prerequisites_install_the_library_the_repository_task_reads_with():
    assert "python3-debian" in PREREQUISITES
