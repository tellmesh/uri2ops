from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "uri2ops/operation_registry/operations.registry.policy"
SOURCE = ROOT / "uri2ops/operation_registry/registry.yaml"
PROJECTION = ROOT / "uri2ops/operation_registry/generated/operations.projection.json"
SIDECAR = ROOT / "uri2ops/operation_registry/generated/operations.projection.json.meta.json"
TOON = ROOT / "uri2ops/operation_registry/generated/operations.toon"


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _find_registry_src() -> Path | None:
    for parent in ROOT.parents:
        candidate = parent / "wellmanifest" / "registry" / "src"
        if candidate.is_dir():
            return candidate
    return None


def test_operation_registry_projection_parity_and_sidecar() -> None:
    assert PROJECTION.is_file()
    assert SIDECAR.is_file()
    assert TOON.is_file()

    reg = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
    proj = json.loads(PROJECTION.read_text(encoding="utf-8"))
    meta = json.loads(SIDECAR.read_text(encoding="utf-8"))

    expected: dict[str, list[str]] = {}
    for scheme, cfg in reg["schemes"].items():
        for op_name, op_cfg in (cfg or {}).get("operations", {}).items():
            expected[f"{scheme}.{op_name}"] = ["write"] if op_cfg.get("side_effects") else ["read"]

    by_id = {entry["id"]: entry for entry in proj["entries"]}
    assert sorted(by_id) == sorted(expected)
    assert meta["entryCount"] == len(expected)
    for op_id, want_effects in expected.items():
        assert by_id[op_id]["effects"] == want_effects

    assert meta["artifactSha256"] == _sha256(PROJECTION)
    assert meta["specSha256"] == _sha256(SPEC)
    assert meta["extraArtifacts"][0]["artifactSha256"] == _sha256(TOON)


def test_operation_registry_policy_dsl_check_when_compiler_available() -> None:
    registry_src = _find_registry_src()
    if registry_src is None:
        return
    env = dict(os.environ)
    env["PYTHONPATH"] = str(registry_src)
    res = subprocess.run(
        [sys.executable, "-m", "wellmanifest_registry.cli", "check", str(SPEC), "--root", str(ROOT)],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "REGISTRY-CHECK-PASS" in res.stdout
