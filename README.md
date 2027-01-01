# uri2ops

[Documentation](docs/README.md) · [Offline verification](docs/ANALYSIS/URI2OPS_OFFLINE_VERIFICATION.md) · [Error catalog](errors/README.md)

## AI Cost Tracking

![PyPI](https://img.shields.io/badge/pypi-costs-blue) ![Version](https://img.shields.io/badge/version-0.5.12-blue) ![Python](https://img.shields.io/badge/python-3.10+-blue) ![License](https://img.shields.io/badge/license-Apache--2.0-green)
![AI Cost](https://img.shields.io/badge/AI%20Cost-$0.15-orange) ![Human Time](https://img.shields.io/badge/Human%20Time-1.5h-blue) ![Model](https://img.shields.io/badge/Model-openrouter%2Fqwen%2Fqwen3--coder--next-lightgrey)

- 🤖 **LLM usage:** $0.1501 (2 commits)
- 👤 **Human dev:** ~$150 (1.5h @ $100/h, 30min dedup)

Generated on 2026-06-15 using [openrouter/qwen/qwen3-coder-next](https://openrouter.ai/qwen/qwen3-coder-next)

---

`uri2ops` is a standalone **URI Operation Registry + Operator Runtime** package extracted from the larger hypervisor architecture.

Operator adapters live under ``agents/operators/*/adapters/``. The union registry
in `uri2ops/operation_registry/registry.yaml` references those modules for CLI use.

```txt
nl2uri -> URI task/workflow graph
uri3   -> URI parsing/routing/validation
uri2ops -> operation registry + operator adapters + execution results
hypervisor -> policy/lifecycle/deployment/audit
```

The key architectural rule:

```txt
Hypervisor does not click, type, or control the OS.
uri2ops executes operator actions through URI-addressed operations.
```

## What is included in v0.1

- URI Operation Registry.
- Operator task schema.
- Mock browser adapter.
- Assertion adapter.
- Screen/input mock adapters.
- Dry-run execution plan.
- Real mock execution with artifacts and JSONL event log.

## v0.2 — Playwright

- Optional Playwright adapter (`--adapter playwright|mock|auto`).
- Real `browser://chrome/page/open`, DOM extraction, screenshot, click.
- Task-scoped browser session shared across steps.
- Workflow artifacts under `artifact://operator/workflows/{task_id}/{run_id}/{step_id}/...`.

## v0.3 — Android

- Android adapter with mock and ADB + UI Automator backends (`--adapter adb|mock|auto`).
- URIs: `android://device/{id}/screenshot`, `dump_ui`, `tap`.
- Tap supports coordinates or selector matched against UI dump XML.

## v0.4 — Windows

- Windows UI Automation adapter with mock and pywinauto backends (`--adapter uia|mock|auto`).
- URIs: `pcwin://window/{id}/focus`, `pcwin://control/{automation_id}/click`.
- Focused window kept in task session for subsequent control clicks.

## v0.5 — Serve + remote registry

- `uri2ops serve --host 127.0.0.1 --port 8791` daemon (FastAPI + uvicorn).
- A2A agent card and `POST /a2a/tasks`.
- MCP-compatible `GET /mcp/tools` and `POST /mcp/tools/call`.
- Remote registry merge from `config/operator_registry.uri.yaml`.

## v0.6 — Physical operations

- Robot/device mock operations for physical-operation planning.
- URIs: `robot://robot/{id}/state`, `move`, `stop`, `mission/{mission_id}/start`.
- URIs: `device://device/{id}/status`, `read`, `write`.
- Real adapters are intentionally not implicit; add `ros2`, `mqtt`, `modbus`,
  `opcua` or vendor SDK adapters behind the same URI contracts.

## CLI

```bash
bash examples/run_all.sh
uri2ops operations list
uri2ops operations describe browser open
uri2ops validate examples/10_browser_operator/task.health.yaml
uri2ops plan examples/10_browser_operator/task.health.yaml
uri2ops import-graph examples/16_nl2uri_operator_bridge/workflow.health.yaml --validate --out /tmp/task.yaml
uri2ops run /tmp/task.yaml --adapter mock --approve
uri2ops run examples/10_browser_operator/task.health.yaml --adapter mock --approve
uri2ops run examples/10_browser_operator/task.health.yaml --adapter playwright --approve
uri2ops run examples/10_browser_operator/task.health.yaml --adapter auto --approve
uri2ops run examples/36_physical_ops/task.robot.yaml --adapter mock --approve
uri2ops run examples/36_physical_ops/task.device.yaml --adapter mock --approve
uri2ops serve --host 127.0.0.1 --port 8791
uri2ops registry list
```

## Why a separate package?

`uri2ops` should remain independent from the hypervisor. The hypervisor can approve, deploy, audit and monitor, but execution details belong here.

## Directory map

```txt
uri2ops/
  operation_registry/
  operator/
  schemas/
  server/
contracts/agents/
docs/
errors/
examples/
  10_browser_operator/
  12_android_operator/
  13_pcwin_operator/
  16_nl2uri_operator_bridge/
  36_physical_ops/
  run_all.sh
tests/test_uri2ops_*.py
```

## Example task

```yaml
task:
  id: check-agent-health
  description: Open the agent health endpoint and verify OK text.

steps:
  - id: open_health
    uri: browser://chrome/page/open
    operation: open
    kind: command
    payload:
      url: http://localhost:8101/health

  - id: read_dom
    uri: browser://chrome/page/active
    operation: extract_dom
    kind: query
    depends_on:
      - open_health

  - id: verify_ok
    uri: assertion://contains
    operation: check
    kind: query
    payload:
      actual_from: read_dom.text
      expected: ok
    depends_on:
      - read_dom
```

## Links

- [URI Operation Registry](https://github.com/tellmesh/tellmesh/blob/9fb05a8ea5daa79800b91994dd3cde8d8167294b/docs/URI_OPERATION_REGISTRY.md)
- [Operator Runtime](https://github.com/tellmesh/tellmesh/blob/9fb05a8ea5daa79800b91994dd3cde8d8167294b/docs/OPERATOR_RUNTIME.md)
- [Security Policy](https://github.com/tellmesh/tellmesh/blob/9fb05a8ea5daa79800b91994dd3cde8d8167294b/docs/OPERATOR_SECURITY.md)
- [Example 10: Browser Operator](examples/10_browser_operator/README.md)
- [CHANGELOG](CHANGELOG.md)
- [TODO](TODO.md)
- [Open issues](https://github.com/tellmesh/uri2ops/issues)


## License

Licensed under Apache-2.0.
