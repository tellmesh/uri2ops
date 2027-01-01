"""Read local package facts without loading operator or server dependencies."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import zlib
from dataclasses import dataclass
from email.parser import BytesHeaderParser
from importlib import metadata
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from uri2ops import __version__


@dataclass(frozen=True)
class Wheel:
    name: str
    size: int
    modified_ns: int
    version: str | None
    issues: tuple[str, ...]


@dataclass(frozen=True)
class Report:
    source: str | None
    head: str | None
    installed: str | None
    editable: bool | None
    wheel: Wheel | None
    issues: tuple[str, ...]


def _git_head(root: Path) -> str | None:
    if not (root / ".git").exists():
        return None
    try:
        # A caller may be running a Git hook in a different repository.
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
            capture_output=True, text=True, timeout=2, check=False,
        )
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None
    commit = result.stdout.strip()
    if not result.returncode and re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", commit):
        return commit
    return None


def _installation() -> tuple[str | None, bool | None]:
    # An editable build leaves an egg-info in the checkout. Its position on
    # sys.path can otherwise mask the environment's actual direct_url.json.
    root = Path(__file__).resolve().parents[1]
    search = sys.path
    if (root / "pyproject.toml").is_file():
        search = [p for p in search if Path(p).resolve() != root]
    dist = next(iter(metadata.distributions(name="uri2ops", path=search)), None)
    if dist is None:
        return None, None
    try:
        direct = json.loads(dist.read_text("direct_url.json") or "{}")
        editable = direct.get("dir_info", {}).get("editable", False)
    except (AttributeError, OSError, ValueError):
        return dist.version, None
    return dist.version, editable if isinstance(editable, bool) else None


def _compare_modules(wheel: ZipFile, root: Path) -> list[str]:
    source = {
        file.relative_to(root).as_posix(): file
        for file in (root / "uri2ops").rglob("*.py")
    }
    modules = {name for name in wheel.namelist() if name.endswith(".py")}
    issues = []
    if not source or source.keys() - modules:
        issues.append("build_file_missing")
    if modules - source.keys():
        issues.append("build_file_unexpected")
    for name in modules & source.keys():
        file = source[name]
        if (file.is_symlink() or wheel.getinfo(name).file_size != file.stat().st_size
                or wheel.read(name) != file.read_bytes()):
            issues.append("build_content_differs")
            break
    return issues


def _inspect_wheel(root: Path, path: Path) -> Wheel:
    info = path.stat()
    version = None
    try:
        with ZipFile(path) as wheel:
            members = wheel.namelist()
            if len(members) != len(set(members)):
                raise BadZipFile("duplicate member")
            manifest, = (n for n in members if n.endswith(".dist-info/METADATA"))
            if wheel.getinfo(manifest).file_size > 1024 * 1024:
                raise BadZipFile("unexpected metadata size")
            headers = BytesHeaderParser().parsebytes(wheel.read(manifest))
            if headers.get("Name", "").lower() != "uri2ops" or not headers.get("Version"):
                raise BadZipFile("unexpected distribution")
            version = headers["Version"]
            issues = _compare_modules(wheel, root)
            if path.name.split("-")[1] != version:
                issues.append("version_mismatch")
    except (BadZipFile, EOFError, OSError, RuntimeError, ValueError, zlib.error):
        issues = ["build_invalid"]
    return Wheel(path.name, info.st_size, info.st_mtime_ns, version, tuple(issues))


def probe(source_dir: Path | None = None, *, include_head: bool = True) -> Report:
    """Compare the active distribution and newest local wheel with this package."""
    root = Path(__file__).resolve().parents[1] if source_dir is None else Path(source_dir)
    installed, editable = _installation()
    version_file = root / "VERSION"
    source = head = wheel = None
    issues: list[str] = []
    # In a regular installation the parent is site-packages, not a checkout.
    if (root / "pyproject.toml").is_file() and (root / "uri2ops/__init__.py").is_file():
        try:
            source = version_file.read_text(encoding="utf-8").strip() or None
            if source is None:
                issues.append("source_version_missing")
        except (OSError, UnicodeError):
            issues.append("source_version_missing")
        if include_head:
            head = _git_head(root)
        try:
            newest = max(
                (p for p in (root / "dist").glob("uri2ops-*.whl")
                 if not p.is_symlink() and p.is_file()),
                key=lambda p: (p.stat().st_mtime_ns, p.name), default=None,
            )
            if newest is not None:
                wheel = _inspect_wheel(root, newest)
                issues.extend(wheel.issues)
        except OSError:
            issues.append("build_unreadable")
    versions = (source, installed, wheel.version if wheel else None)
    if any(v is not None and v != __version__ for v in versions):
        issues.append("version_mismatch")
    return Report(source, head, installed, editable, wheel, tuple(dict.fromkeys(issues)))
