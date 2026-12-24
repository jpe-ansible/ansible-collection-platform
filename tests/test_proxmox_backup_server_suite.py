"""An unknown Debian release leaves the suite empty and stops the role."""

import unittest
from pathlib import Path

import jinja2
import yaml

ROLE = Path(__file__).resolve().parents[1] / "roles/proxmox_backup_server"


class RepositorySuite(unittest.TestCase):
    def setUp(self):
        self.default = yaml.safe_load((ROLE / "defaults/main.yml").read_text())["proxmox_backup_server_repo_suite"]
        self.tasks = yaml.safe_load((ROLE / "tasks/main.yml").read_text())

    def suite(self, facts):
        return jinja2.Environment().from_string(self.default).render(ansible_facts=facts)

    def test_only_an_unknown_release_stops_the_role(self):
        names = [task["name"] for task in self.tasks]
        position = names.index("Assert the repository suite is known")
        self.assertEqual(position, names.index("Gather OS facts") + 1)
        condition = jinja2.Environment().compile_expression(self.tasks[position]["ansible.builtin.assert"]["that"])
        self.assertFalse(condition(proxmox_backup_server_repo_suite=self.suite({})))
        self.assertTrue(condition(proxmox_backup_server_repo_suite=self.suite({"distribution_release": "trixie"})))


if __name__ == "__main__":
    unittest.main()
