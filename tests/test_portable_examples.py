"""Contract for the public task paths in source archives and split checkouts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

import pytest

from uri2ops.operator.task import load_task
from uri2ops.operator.validator import validate_task_file


ROOT = Path(__file__).resolve().parents[1]
TASKS = {
    "12_android_operator": ("task.android.yaml",),
    "13_pcwin_operator": ("task.pcwin.yaml",),
    "36_physical_ops": ("task.robot.yaml", "task.device.yaml"),
}
VERSION = "9fb05a8ea5daa79800b91994dd3cde8d8167294b"


def test_exact_portable_inventory_and_origin():
    manifest = json.loads((ROOT / "examples/portable-examples.json").read_bytes())
    assert manifest["repository"] == "https://github.com/tellmesh/tellmesh"
    assert manifest["commit"] == VERSION
    assert manifest["license"] == "Apache-2.0"
    expected = {
        f"examples/{folder}/{file}"
        for folder, tasks in TASKS.items()
        for file in ("LICENSE", "ABOUT.md", "README.md", "run.sh", *tasks)
    }
    assert set(manifest["files"]) == expected
    for name in sorted(expected):
        path = ROOT / name
        assert path.resolve(strict=True) == path and path.is_file(), name
        payload = path.read_bytes()
        assert manifest["files"][name] == {
            "source": "LICENSE" if path.name == "LICENSE" else name,
            "bytes": len(payload),
            "mode": "100755" if path.name == "run.sh" else "100644",
            "sha256": hashlib.sha256(payload).hexdigest(),
        }, name


@pytest.mark.parametrize(
    "relative",
    [f"{folder}/{task}" for folder, tasks in TASKS.items() for task in tasks],
)
def test_archived_tasks_are_valid_locally(relative):
    # The shared repo_root fixture can point at an independent Tellmesh input.
    task = ROOT / "examples" / relative
    assert validate_task_file(task) == []
    assert load_task(task)


def test_git_distribution_has_no_unresolved_links():
    """Catch dangling split-repository symlinks even when their targets exist locally."""
    if not (ROOT / ".git").exists():
        # A plain source tar has no Git index. Inspect its actual example paths.
        for path in (ROOT / "examples").rglob("*"):
            assert path.resolve(strict=True).is_relative_to(ROOT), path
        return
    entries = subprocess.check_output(
        ["git", "ls-files", "--stage", "-z"], cwd=ROOT
    ).decode().split("\0")
    modes = {}
    for entry in filter(None, entries):
        metadata, name = entry.split("\t", 1)
        mode, _, stage = metadata.split()
        assert stage == "0", name
        modes[name] = mode
        if mode == "120000":
            path = ROOT / name
            assert path.resolve(strict=True).is_relative_to(ROOT), name
    for folder in TASKS:
        assert modes[f"examples/{folder}/run.sh"] == "100755"
