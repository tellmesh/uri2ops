from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from uri2ops import __version__, version_probe


def _warn_drift(report: version_probe.Report) -> None:
    if report.issues:
        print("uri2ops: " + ", ".join(report.issues), file=sys.stderr)


class _VersionAction(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        report = version_probe.probe()
        print(f"uri2ops {__version__}")
        print(f"source: {report.source or 'unavailable'} (commit {report.head or 'unavailable'})")
        mode = {True: "editable", False: "standard", None: "unknown"}
        print(f"installed: {report.installed or 'unavailable'} ({mode[report.editable]})")
        wheel = report.wheel
        if wheel is None:
            print("built: unavailable")
        else:
            parity = ", ".join(wheel.issues) if wheel.issues else "modules match"
            print(f"built: {wheel.name} ({wheel.size} bytes, mtime_ns={wheel.modified_ns}, {parity})")
        _warn_drift(report)
        parser.exit(1 if report.issues else 0)


def _print(data) -> None:
    import yaml

    print(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def operations_cmd(args) -> int:
    from uri2ops.operation_registry.validator import validate_operation_registry
    from uri2ops.remote_registry.loader import resolve_operation_registry

    registry = resolve_operation_registry()
    if args.action == "list":
        _print({"operations": [spec.to_dict() for spec in registry.list()]})
        return 0
    if args.action == "describe":
        spec = registry.require(args.scheme, args.operation)
        _print(spec.to_dict())
        return 0
    if args.action == "validate":
        errors = validate_operation_registry(registry)
        if errors:
            _print({"ok": False, "errors": errors})
            return 1
        _print({"ok": True})
        return 0
    raise SystemExit(f"Unknown operations action: {args.action}")


def registry_cmd(args) -> int:
    from uri2ops.operation_registry.validator import validate_operation_registry
    from uri2ops.remote_registry.loader import list_remote_sources, resolve_operation_registry

    if args.action == "list":
        _print({"sources": list_remote_sources()})
        return 0
    if args.action == "validate":
        registry = resolve_operation_registry()
        errors = validate_operation_registry(registry)
        if errors:
            _print({"ok": False, "errors": errors})
            return 1
        _print({"ok": True, "operations": len(registry.list())})
        return 0
    raise SystemExit(f"Unknown registry action: {args.action}")


def validate_cmd(args) -> int:
    from uri2ops.operator.validator import validate_task_file

    errors = validate_task_file(args.path)
    if errors:
        _print({"ok": False, "errors": errors})
        return 1
    _print({"ok": True, "path": args.path})
    return 0


def plan_cmd(args) -> int:
    from uri2ops.operator.runner import plan_task
    from uri2ops.operator.task import load_task

    task = load_task(args.path)
    _print({"task": task.id, "plan": plan_task(task)})
    return 0


def run_cmd(args) -> int:
    from uri2ops.operator.runner import run_task
    from uri2ops.operator.task import load_task

    task = load_task(args.path)
    result = run_task(task, dry_run=args.dry_run, approve=args.approve, adapter=args.adapter)
    _print(result.to_dict())
    return 0 if result.ok else 2


def import_graph_cmd(args) -> int:
    from uri2ops.operator.graph_bridge import convert_graph_file, parse_operator_task, write_operator_task
    from uri2ops.operator.validator import validate_task_data

    payload, warnings = convert_graph_file(args.path)
    body = {key: value for key, value in payload.items() if key in {"task", "steps"}}
    if args.validate:
        errors = validate_task_data(body)
        if errors:
            _print({"ok": False, "errors": errors})
            return 1
    if args.out:
        path = write_operator_task(payload, args.out)
        output = {"ok": True, "path": str(path), "skipped_steps": payload.get("skipped_steps", [])}
        if warnings:
            output["warnings"] = warnings
        _print(output)
    else:
        emitted = dict(payload)
        if warnings:
            emitted["warnings"] = warnings
        _print(emitted)
    if args.run:
        from uri2ops.operator.runner import run_task

        task = parse_operator_task(payload)
        result = run_task(task, dry_run=args.dry_run, approve=args.approve, adapter=args.adapter)
        _print(result.to_dict())
        return 0 if result.ok else 2
    return 0


def serve_cmd(args) -> int:
    try:
        import uvicorn
    except ImportError as exc:
        raise SystemExit(
            'uvicorn is required for uri2ops serve: pip install -e "packages/uri2ops[server]"'
        ) from exc
    from uri2ops.server.app import create_app

    base_url = f"http://{args.host}:{args.port}"
    app = create_app(root=Path.cwd(), base_url=base_url)
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
    return 0


def environments_cmd(args) -> int:
    from uri2ops.server.runtime_profiles import export_environments_payload

    if args.action == "validate":
        from uri2ops.server.runtime_profiles import validate_runtime_registry

        errors = validate_runtime_registry(root=args.root)
        payload = {"ok": not errors, "errors": errors}
        if args.format == "json":
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            _print(payload)
        return 0 if not errors else 1

    payload = export_environments_payload(root=args.root)
    if args.format == "json":
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        _print(payload)
    return 0


def mcp_call_cmd(args) -> int:
    import httpx

    from uri2ops.server.runtime_profiles import default_mcp_base_url

    arguments = json.loads(args.arguments)
    if args.environment:
        arguments["environment"] = args.environment
    if args.render:
        arguments["render"] = args.render
    payload = {"name": args.tool, "arguments": arguments}
    params = {"render": args.render} if args.render else None
    base_url = args.base_url or default_mcp_base_url(args.tool)
    url = f"{base_url.rstrip('/')}/mcp/tools/call"
    response = httpx.post(url, json=payload, params=params, timeout=args.timeout)
    if response.status_code >= 400:
        print(response.text, file=sys.stderr)
        return 1
    content_type = response.headers.get("content-type", "")
    if "application/pdf" in content_type:
        out = sys.stdout.buffer
        if args.output:
            Path(args.output).write_bytes(response.content)
        else:
            out.write(response.content)
        return 0
    text = response.text
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="uri2ops")
    parser.add_argument("--version", nargs=0, action=_VersionAction,
                        help="Show local source, installation and wheel parity, then exit")
    sub = parser.add_subparsers(dest="cmd", required=True)

    ops = sub.add_parser("operations")
    ops_sub = ops.add_subparsers(dest="action", required=True)
    ops_sub.add_parser("list")
    desc = ops_sub.add_parser("describe")
    desc.add_argument("scheme")
    desc.add_argument("operation")
    ops_sub.add_parser("validate")
    ops.set_defaults(func=operations_cmd)

    reg = sub.add_parser("registry")
    reg_sub = reg.add_subparsers(dest="action", required=True)
    reg_sub.add_parser("list")
    reg_sub.add_parser("validate")
    reg.set_defaults(func=registry_cmd)

    val = sub.add_parser("validate")
    val.add_argument("path")
    val.set_defaults(func=validate_cmd)

    plan = sub.add_parser("plan")
    plan.add_argument("path")
    plan.set_defaults(func=plan_cmd)

    run = sub.add_parser("run")
    run.add_argument("path")
    run.add_argument("--dry-run", action="store_true")
    run.add_argument("--approve", action="store_true")
    run.add_argument("--adapter", default="auto", choices=["mock", "playwright", "adb", "uia", "auto"])
    run.set_defaults(func=run_cmd)

    imp = sub.add_parser("import-graph", help="Extract uri2ops operator task from nl2uri graph/task YAML")
    imp.add_argument("path")
    imp.add_argument("-o", "--out", help="Write operator task YAML to this path")
    imp.add_argument("--validate", action="store_true", help="Validate converted task against uri2ops registry")
    imp.add_argument("--run", action="store_true", help="Run converted task after import")
    imp.add_argument("--dry-run", action="store_true")
    imp.add_argument("--approve", action="store_true")
    imp.add_argument("--adapter", default="mock", choices=["mock", "playwright", "adb", "uia", "auto"])
    imp.set_defaults(func=import_graph_cmd)

    serve = sub.add_parser("serve", help="Run uri2ops HTTP daemon with A2A and MCP wrappers")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8791)
    serve.set_defaults(func=serve_cmd)

    env = sub.add_parser("environments", help="List execution environment and operator profiles")
    env_sub = env.add_subparsers(dest="action", required=True)
    env_list = env_sub.add_parser("list", help="Show config/runtime_environments.yaml")
    env_list.add_argument("--root", help="Repo root (defaults to cwd walk-up)")
    env_list.add_argument("--format", choices=["yaml", "json"], default="yaml")
    env_list.set_defaults(func=environments_cmd, action="list")
    env_validate = env_sub.add_parser("validate", help="Validate runtime environment registry")
    env_validate.add_argument("--root", help="Repo root (defaults to cwd walk-up)")
    env_validate.add_argument("--format", choices=["yaml", "json"], default="yaml")
    env_validate.set_defaults(func=environments_cmd, action="validate")

    mcp = sub.add_parser("mcp", help="Call uri2ops MCP tools over HTTP")
    mcp_sub = mcp.add_subparsers(dest="action", required=True)
    call = mcp_sub.add_parser("call", help="POST /mcp/tools/call")
    call.add_argument("tool", help="MCP tool name, e.g. browser_open")
    call.add_argument(
        "--arguments",
        default='{"approve": true}',
        help='JSON object for MCP arguments (default: {"approve": true})',
    )
    call.add_argument(
        "--environment",
        choices=["local", "python", "docker", "mock", "remote"],
        help="Execution environment for browser/desktop ops",
    )
    call.add_argument(
        "--render",
        choices=["text", "ascii", "markdown", "html", "pdf"],
        help="Render browser page results instead of raw JSON",
    )
    call.add_argument("--base-url", default=None, help="uri2ops base URL (defaults from runtime registry)")
    call.add_argument("--timeout", type=float, default=120.0)
    call.add_argument("-o", "--output", help="Write rendered body to file (required for pdf without stdout pipe)")
    call.set_defaults(func=mcp_call_cmd)

    args = parser.parse_args(argv)
    _warn_drift(version_probe.probe(include_head=False))
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
