"""Small, offline installation and distribution fixtures for the version probe."""

import os
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from uri2ops import __version__, version_probe as vp
from uri2ops.version_probe import _installation as REAL_INSTALLATION


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    (tmp_path / "uri2ops/operators").mkdir(parents=True)
    (tmp_path / "uri2ops/__init__.py").write_bytes(b"")
    (tmp_path / "uri2ops/operators/mock.py").write_bytes(b"ok = True\n")
    (tmp_path / "VERSION").write_text(__version__ + "\n")
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "uri2ops"\n')
    (tmp_path / "dist").mkdir()
    monkeypatch.setattr(vp, "_installation", lambda: (__version__, True))
    return tmp_path


def build(root, version=__version__, *, name="uri2ops", extra=None, omit=None):
    target = root / "dist" / f"{name}-{version}-py3-none-any.whl"
    with ZipFile(target, "w") as archive:
        archive.writestr(
            f"{name}-{version}.dist-info/METADATA",
            f"Name: {name}\nVersion: {version}\n\n",
        )
        for path in (root / "uri2ops").rglob("*.py"):
            if path.name != omit:
                archive.write(path, path.relative_to(root))
        if extra:
            archive.writestr(extra, b"")
    return target


def test_reports_newest_matching_wheel_and_nested_bytes(checkout):
    older = build(checkout, "0.0.1")
    latest = build(checkout)
    other = build(checkout, name="another")
    for n, file in enumerate((older, latest, other), 1):
        os.utime(file, (n, n))
    report = vp.probe(checkout)
    assert report.source == report.installed == report.wheel.version == __version__
    assert report.editable and report.head is None and not report.issues
    assert report.wheel.name == latest.name
    assert report.wheel.size == latest.stat().st_size
    assert report.wheel.modified_ns == latest.stat().st_mtime_ns
    (checkout / "uri2ops/operators/mock.py").write_bytes(b"ok = None\n")
    assert vp.probe(checkout).issues == ("build_content_differs",)


@pytest.mark.parametrize("kwargs,expected", [
    ({"omit": "mock.py"}, "build_file_missing"),
    ({"extra": "uri2ops/stale.py"}, "build_file_unexpected"),
    ({"version": "0.0.1"}, "version_mismatch"),
])
def test_wheel_drift(checkout, kwargs, expected):
    build(checkout, **kwargs)
    assert vp.probe(checkout).issues == (expected,)


def test_archive_error_is_visible(checkout):
    path = build(checkout)
    path.write_bytes(b"not a wheel")
    assert vp.probe(checkout).issues == ("build_invalid",)
    path = build(checkout)
    with ZipFile(path, "a") as archive, pytest.warns(UserWarning):
        archive.writestr("uri2ops/__init__.py", b"")
    assert vp.probe(checkout).issues == ("build_invalid",)


def test_absent_facts_do_not_claim_parity(checkout, monkeypatch):
    monkeypatch.setattr(vp, "_installation", lambda: (None, None))
    report = vp.probe(checkout)
    assert report.wheel is report.installed is report.editable is report.head is None
    assert report.source == __version__ and not report.issues
    (checkout / "VERSION").unlink()
    assert vp.probe(checkout).issues == ("source_version_missing",)
    (checkout / "pyproject.toml").unlink()
    build(checkout)
    report = vp.probe(checkout)
    assert report.source is report.wheel is None


def test_mismatched_runtime_metadata(checkout, monkeypatch):
    monkeypatch.setattr(vp, "_installation", lambda: ("0.0.1", False))
    assert vp.probe(checkout).issues == ("version_mismatch",)
    monkeypatch.setattr(vp, "_installation", lambda: (__version__, True))
    (checkout / "VERSION").write_text("0.0.2")
    assert vp.probe(checkout).issues == ("version_mismatch",)


@pytest.mark.parametrize("direct,editable", [
    ('{"dir_info":{"editable":true}}', True),
    (None, False),
    ("{", None),
    ('{"dir_info":{"editable":"false"}}', None),
])
def test_installation_type(monkeypatch, direct, editable):
    dist = SimpleNamespace(version="1.0", read_text=lambda name: direct)
    monkeypatch.setattr(vp.metadata, "distributions", lambda **kw: [dist])
    assert vp._installation() == ("1.0", editable)


def test_uninstalled_package(monkeypatch):
    monkeypatch.setattr(vp.metadata, "distributions", lambda **kw: [])
    assert vp._installation() == (None, None)


def test_git_identity_is_local_and_optional(checkout, monkeypatch):
    (checkout / ".git").write_text("gitdir: absent")
    monkeypatch.setenv("GIT_DIR", "/another-repository")
    calls = []

    def observe(cmd, **kwargs):
        assert Path(cmd[2]) == checkout
        assert "GIT_DIR" not in kwargs["env"]
        calls.append(cmd)
        return SimpleNamespace(returncode=0, stdout="e" * 40 + "\n")

    monkeypatch.setattr(vp.subprocess, "run", observe)
    assert vp.probe(checkout, include_head=False).head is None
    assert not calls
    assert vp.probe(checkout).head == "e" * 40
    assert len(calls) == 1

    def missing(*args, **kwargs):
        raise FileNotFoundError

    monkeypatch.setattr(vp.subprocess, "run", missing)
    assert vp.probe(checkout).head is None


def test_checkout_metadata_cannot_mask_active_installation(checkout, monkeypatch):
    site = checkout / "site-packages"
    (checkout / "uri2ops.egg-info").mkdir()
    (checkout / "uri2ops.egg-info/PKG-INFO").write_text("Name: uri2ops\nVersion: 0.0.1\n")
    info = site / f"uri2ops-{__version__}.dist-info"
    info.mkdir(parents=True)
    (info / "METADATA").write_text(f"Name: uri2ops\nVersion: {__version__}\n")
    (info / "direct_url.json").write_text('{"dir_info":{"editable":true}}')
    monkeypatch.setattr(vp, "__file__", str(checkout / "uri2ops/version_probe.py"))
    monkeypatch.setattr(vp.sys, "path", [str(checkout), str(site)])
    # Exercise the real metadata resolver rather than the checkout stub.
    assert REAL_INSTALLATION() == (__version__, True)
