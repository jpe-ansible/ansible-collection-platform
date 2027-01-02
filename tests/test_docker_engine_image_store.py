"""A Docker host that holds data keeps its image store."""

import json
from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

from role_task_support import evaluate


TASKS = yaml.safe_load(
    (Path(__file__).resolve().parents[1] / "roles/docker_engine/tasks/daemon_json.yml").read_text()
)
KEEP = next(
    task for task in TASKS if task["name"] == "Keep the image store that holds containers or images"
)
SNAPSHOTTER = [["driver-type", "io.containerd.snapshotter.v1"]]


@pytest.mark.parametrize(
    "driver, status, images, expected",
    [
        ("overlayfs", SNAPSHOTTER, 1, {"features": {"containerd-snapshotter": True}}),
        (
            "overlay2",
            [],
            1,
            {"storage-driver": "overlay2", "features": {"containerd-snapshotter": False}},
        ),
        ("overlayfs", SNAPSHOTTER, 0, None),
    ],
)
def test_image_store_of_a_host_with_data_is_kept(driver, status, images, expected):
    info = {"Driver": driver, "DriverStatus": status, "Containers": 0, "Images": images}
    variables = {"docker_engine_daemon_info": {"rc": 0, "stdout": json.dumps(info)}}
    variables["docker_engine_daemon_info_data"] = info
    assert evaluate(KEEP["when"], **variables) is (expected is not None)
    if expected is not None:
        templar = Templar(loader=DataLoader(), variables=variables)
        fact = KEEP["ansible.builtin.set_fact"]["docker_engine_daemon_json_storage"]
        assert templar.template(trust_as_template(fact)) == expected
