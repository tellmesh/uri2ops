from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from uri2ops.operation_registry.models import OperationRegistry
from uri2ops.operation_registry.uri_mapping import resolve_registry_target
from uri2ops.remote_registry.loader import resolve_operation_registry

from .models import OperatorTask, TaskStep
from .task import parse_task


def _slug(text: str) -> str:
    import re

    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-") or "operator-task"


def _node_list(nodes: Any) -> list[dict[str, Any]]:
    if isinstance(nodes, dict):
        return [dict(value, id=node_id) for node_id, value in nodes.items()]
    return [dict(node) for node in (nodes or [])]


def extract_plan_payload(data: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    prompt = str(data.get("source_prompt") or "")
    if "graph" in data and isinstance(data["graph"], dict):
        graph = data["graph"]
        meta = {
            "id": graph.get("id"),
            "description": graph.get("description") or prompt,
        }
        return meta, _node_list(graph.get("nodes")), "workflow_graph"
    if "task" in data and "steps" in data:
        task = data["task"] if isinstance(data.get("task"), dict) else {}
        meta = {
            "id": task.get("id"),
            "description": task.get("description") or prompt,
        }
        return meta, _node_list(data.get("steps")), "task_graph"
    if "steps" in data:
        task = data.get("task") if isinstance(data.get("task"), dict) else {}
        meta = {
            "id": task.get("id"),
            "description": task.get("description") or prompt,
        }
        return meta, _node_list(data.get("steps")), "task_graph"
    raise ValueError("Input must contain graph.nodes or task/steps")


def _is_operator_node(node: dict[str, Any], *, registry: OperationRegistry) -> bool:
    uri = str(node.get("uri") or "")
    if not uri or ":" not in uri:
        return False
    operation = str(node.get("operation") or "read")
    scheme, mapped_operation = resolve_registry_target(uri, operation)
    return registry.get(scheme, mapped_operation) is not None


def _rewire_dependencies(
    node: dict[str, Any],
    *,
    kept_ids: set[str],
    nodes_by_id: dict[str, dict[str, Any]],
) -> list[str]:
    resolved: list[str] = []
    pending = [str(item) for item in node.get("depends_on") or []]
    seen: set[str] = set()
    while pending:
        dep = pending.pop(0)
        if dep in seen:
            continue
        seen.add(dep)
        if dep in kept_ids:
            if dep not in resolved:
                resolved.append(dep)
            continue
        skipped = nodes_by_id.get(dep)
        if skipped:
            pending.extend(str(item) for item in skipped.get("depends_on") or [])
    return resolved


def _normalize_step(node: dict[str, Any]) -> dict[str, Any]:
    uri = str(node["uri"])
    raw_scheme = uri.split(":", 1)[0]
    operation = str(node.get("operation") or "read")
    _, mapped_operation = resolve_registry_target(uri, operation)
    step: dict[str, Any] = {
        "id": str(node["id"]),
        "uri": uri,
        "operation": mapped_operation,
        "kind": str(node.get("kind") or "query"),
    }
    if isinstance(node.get("payload"), dict) and node["payload"]:
        step["payload"] = dict(node["payload"])
    if node.get("expect"):
        step["expect"] = dict(node["expect"])
    if raw_scheme == "dom" and step["operation"] == "extract_dom" and "browser" not in uri:
        step["uri"] = uri.replace("dom://", "browser://", 1)
    return step


def graph_to_operator_task(
    data: dict[str, Any],
    *,
    registry: OperationRegistry | None = None,
) -> tuple[dict[str, Any], list[str]]:
    registry = registry or resolve_operation_registry()
    meta, nodes, source_kind = extract_plan_payload(data)
    nodes_by_id = {str(node["id"]): node for node in nodes if node.get("id")}
    kept_nodes = [node for node in nodes if _is_operator_node(node, registry=registry)]
    kept_ids = {str(node["id"]) for node in kept_nodes}
    warnings: list[str] = []
    for node in nodes:
        node_id = str(node.get("id") or "")
        if node_id and node_id not in kept_ids:
            warnings.append(f"skipped non-operator step {node_id!r} ({node.get('uri')})")
    if not kept_nodes:
        raise ValueError("no operator steps remain after filtering (browser, assertion, screen, input, ...)")
    steps: list[dict[str, Any]] = []
    for node in kept_nodes:
        step = _normalize_step(node)
        deps = _rewire_dependencies(node, kept_ids=kept_ids, nodes_by_id=nodes_by_id)
        if deps:
            step["depends_on"] = deps
        steps.append(step)
    task_id = str(meta.get("id") or _slug(str(meta.get("description") or "operator-task")))
    payload = {
        "task": {
            "id": task_id,
            "description": str(meta.get("description") or ""),
        },
        "steps": steps,
        "source_kind": source_kind,
    }
    if skipped := [node_id for node_id in nodes_by_id if node_id not in kept_ids]:
        payload["skipped_steps"] = skipped
    return payload, warnings


def task_to_dict(task: OperatorTask) -> dict[str, Any]:
    return {
        "task": {"id": task.id, "description": task.description},
        "steps": [
            {
                "id": step.id,
                "uri": step.uri,
                "operation": step.operation,
                "kind": step.kind,
                **({"payload": step.payload} if step.payload else {}),
                **({"depends_on": step.depends_on} if step.depends_on else {}),
                **({"expect": step.expect} if step.expect else {}),
            }
            for step in task.steps
        ],
    }


def load_graph_file(path: str | Path) -> dict[str, Any]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError("Graph file must contain a YAML mapping")
    if "nl2uri" in data and isinstance(data.get("graph"), dict):
        return data
    if "nl2uri" in data and isinstance(data.get("task"), dict) and "steps" in data:
        return data
    return data


def convert_graph_file(path: str | Path, *, registry: OperationRegistry | None = None) -> tuple[dict[str, Any], list[str]]:
    return graph_to_operator_task(load_graph_file(path), registry=registry)


def write_operator_task(payload: dict[str, Any], path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    body = {key: value for key, value in payload.items() if key not in {"source_kind", "skipped_steps"}}
    out.write_text(yaml.safe_dump(body, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return out


def parse_operator_task(payload: dict[str, Any]) -> OperatorTask:
    body = {key: value for key, value in payload.items() if key not in {"source_kind", "skipped_steps"}}
    return parse_task(body)
