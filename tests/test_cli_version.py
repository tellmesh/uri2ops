"""Verify the entry point works before optional operator imports."""

import subprocess
import sys
from pathlib import Path

import pytest

from uri2ops import __version__, cli, version_probe


def test_version_and_help_work_without_third_party_packages():
    root = Path(__file__).resolve().parents[1]
    command = [sys.executable, "-IBS", "-c", (
        "import sys; sys.path.insert(0,sys.argv.pop(1)); "
        "from uri2ops.cli import main; "
        "sys.exit(main())"
    ), str(root)]
    for flag in ("--version", "--help"):
        run = subprocess.run([*command, flag], cwd=root.parent,
                             capture_output=True, text=True, timeout=15)
        assert run.returncode == 0, run.stderr
        if flag == "--help":
            assert "--version" in run.stdout and "operations" in run.stdout
        else:
            assert f"uri2ops {__version__}" in run.stdout
            assert f"source: {__version__}" in run.stdout
            assert "installed: unavailable" in run.stdout


def test_cli_exposes_independent_source_install_and_build_facts(monkeypatch, capsys):
    wheel = version_probe.Wheel("sample.whl", 123, 456, __version__, ())
    facts = version_probe.Report(__version__, "c" * 40, __version__, True, wheel, ())
    monkeypatch.setattr(version_probe, "probe", lambda: facts)
    with pytest.raises(SystemExit) as result:
        cli.main(["--version"])
    assert result.value.code == 0
    out, err = capsys.readouterr()
    assert not err
    assert "c" * 40 in out and "editable" in out
    assert "built: sample.whl" in out and "123 bytes" in out and "mtime_ns=456" in out
    assert "match" in out


def test_drift_fails_the_probe_and_warns_before_regular_dispatch(monkeypatch, capsys):
    facts = version_probe.Report("0.0.1", None, __version__, False, None, ("version_mismatch",))
    monkeypatch.setattr(version_probe, "probe", lambda **kw: facts)
    calls = []
    monkeypatch.setattr(cli, "operations_cmd", lambda args: calls.append(args.action) or 0)
    with pytest.raises(SystemExit) as result:
        cli.main(["--version"])
    assert result.value.code != 0 and not calls
    out, err = capsys.readouterr()
    assert "version_mismatch" in err and "built: unavailable" in out
    assert cli.main(["operations", "list"]) == 0 and calls == ["list"]
    assert "version_mismatch" in capsys.readouterr().err


def test_normal_dispatch_and_required_subcommand_are_unchanged(monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "validate_cmd", lambda args: calls.append(args.path) or 7)
    assert cli.main(["validate", "task.yaml"]) == 7
    assert [str(p) for p in calls] == ["task.yaml"]
    with pytest.raises(SystemExit) as result:
        cli.main([])
    assert result.value.code == 2


def test_distribution_consistency_gate():
    assert not version_probe.probe(include_head=False).issues
