"""Every verify playbook renders the roles' own files and passes its own assertions."""

import subprocess
from pathlib import Path

import pytest

TESTS = Path(__file__).parent
# The other files under verify are task lists that these playbooks include.
PLAYBOOKS = [
    path
    for path in [
        *sorted(TESTS.glob("template_render/verify/*.yml")),
        *sorted(TESTS.glob("object_storage_*/verify_*.yml")),
    ]
    if "\n  hosts:" in path.read_text(encoding="utf-8")
]


@pytest.mark.parametrize("playbook", PLAYBOOKS, ids=lambda path: path.stem)
def test_templates_render(playbook, tmp_path):
    result = subprocess.run(
        ["ansible-playbook", playbook, "-e", f"render_tmp={tmp_path}"]
        + ["-c", "local"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
