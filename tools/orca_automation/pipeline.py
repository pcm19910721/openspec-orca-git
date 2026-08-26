"""Deterministic supervised Orca lifecycle; validation remains coordinator-owned."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from .client import CommandError, ProcessClient
from .contract import TaskContract, topological
from .gate import GateReport, inspect_worktree


@dataclass(frozen=True)
class TaskExecution:
    task_id: str
    orca_task_id: str
    dispatch_id: str
    worktree_id: str
    worktree_path: str
    gate: Optional[GateReport]
    errors: Tuple[str, ...]


@dataclass(frozen=True)
class PipelineReport:
    run_id: str
    tasks: Tuple[TaskExecution, ...]
    errors: Tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.errors and all(not item.errors for item in self.tasks)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok, "runId": self.run_id, "errors": list(self.errors),
            "tasks": [
                {
                    "taskId": item.task_id, "orcaTaskId": item.orca_task_id,
                    "dispatchId": item.dispatch_id, "worktreeId": item.worktree_id,
                    "worktreePath": item.worktree_path,
                    "gate": item.gate.as_dict() if item.gate else None,
                    "errors": list(item.errors),
                }
                for item in self.tasks
            ],
        }


def _id(value: Dict[str, Any], entity: str) -> str:
    nested = value.get(entity)
    if isinstance(nested, dict) and isinstance(nested.get("id"), str):
        return nested["id"]
    direct = value.get(entity + "Id")
    if isinstance(direct, str):
        return direct
    if entity in ("run", "task") and isinstance(value.get("id"), str):
        return value["id"]
    return ""


def _worktree(value: Dict[str, Any]) -> Tuple[str, str]:
    direct_id = value.get("worktreeId") or value.get("worktree_id")
    direct_path = value.get("worktreePath") or value.get("worktree_path")
    if isinstance(direct_id, str) and isinstance(direct_path, str):
        return direct_id, direct_path
    nested = value.get("worktree")
    if isinstance(nested, dict):
        worktree_id = nested.get("id") or nested.get("worktreeId")
        path = nested.get("path") or nested.get("worktreePath")
        if isinstance(worktree_id, str) and isinstance(path, str):
            return worktree_id, path
    for child in value.values():
        if isinstance(child, dict):
            found = _worktree(child)
            if all(found):
                return found
    return "", ""


def _events(value: Any) -> Iterable[Dict[str, Any]]:
    if isinstance(value, dict):
        if value.get("type") in ("worker_done", "question", "escalation"):
            yield value
        for child in value.values():
            yield from _events(child)
    elif isinstance(value, list):
        for child in value:
            yield from _events(child)


def _field(message: Dict[str, Any], name: str) -> Any:
    if name in message:
        return message[name]
    payload = message.get("payload")
    return payload.get(name) if isinstance(payload, dict) else None


def _matching_event(value: Dict[str, Any], task_id: str, dispatch_id: str) -> Optional[Dict[str, Any]]:
    for message in _events(value):
        message_task = _field(message, "taskId")
        message_dispatch = _field(message, "dispatchId")
        if message_task in (None, task_id) and message_dispatch in (None, dispatch_id):
            return message
    return None


def _delivery_id(value: Dict[str, Any]) -> str:
    delivery = value.get("delivery")
    if isinstance(delivery, dict):
        found = delivery.get("id") or delivery.get("deliveryId")
        if isinstance(found, str):
            return found
    found = value.get("deliveryId")
    return found if isinstance(found, str) else ""


def _release_worker(client: ProcessClient, dispatch_id: str) -> None:
    args = ["orchestration", "worker-release", "--dispatch", dispatch_id]
    try:
        client.orca(args)
    except CommandError as exc:
        diagnostic = "\n".join((str(exc), exc.stdout, exc.stderr))
        recoverable = ("tab_not_found", "release_pending", "release_unknown")
        if not any(marker in diagnostic for marker in recoverable):
            raise
        client.orca(args)


def _worker_state(value: Dict[str, Any]) -> str:
    worker = value.get("worker")
    state = worker.get("state") if isinstance(worker, dict) else None
    return state if isinstance(state, str) else ""


def _dispatch_id(value: Any) -> str:
    if not isinstance(value, dict):
        return ""
    direct = value.get("dispatchId") or value.get("dispatch_id")
    if isinstance(direct, str):
        return direct
    dispatch = value.get("dispatch")
    if isinstance(dispatch, dict) and isinstance(dispatch.get("id"), str):
        return dispatch["id"]
    for child in value.values():
        found = _dispatch_id(child)
        if found:
            return found
    return ""


def _structured_start_receipt(error: CommandError) -> Tuple[str, Dict[str, Any]]:
    envelope = error.envelope
    if not isinstance(envelope, dict):
        return "", {}
    result = envelope.get("result")
    receipt = result if isinstance(result, dict) else envelope
    return _dispatch_id(receipt), receipt


def _dispatch_from_task(
    client: ProcessClient, run_id: str, task_id: str, known: set,
) -> Tuple[str, Dict[str, Any]]:
    try:
        shown = client.orca(["orchestration", "dispatch-show", "--task", task_id])
    except CommandError:
        return "", {}
    dispatch = shown.get("dispatch")
    if not isinstance(dispatch, dict):
        return "", {}
    dispatch_id = dispatch.get("id")
    dispatch_run = dispatch.get("runId") or dispatch.get("run_id")
    dispatch_task = dispatch.get("taskId") or dispatch.get("task_id")
    if not isinstance(dispatch_id, str) or dispatch_id in known:
        return "", {}
    if dispatch_run != run_id or dispatch_task != task_id:
        return "", {}
    try:
        return dispatch_id, client.orca(["orchestration", "worker-show", "--dispatch", dispatch_id])
    except CommandError:
        return "", {}


def _reconcile_dispatch(
    client: ProcessClient, run_id: str, task_id: str, known: set,
    attempts: int = 8, delay_seconds: float = 0.25,
) -> Tuple[str, Dict[str, Any]]:
    candidates: List[Dict[str, Any]] = []
    for attempt in range(attempts):
        dispatch_id, shown = _dispatch_from_task(client, run_id, task_id, known)
        if dispatch_id:
            return dispatch_id, shown
        listing = client.orca(["orchestration", "worker-list"])
        workers = listing.get("workers")
        if not isinstance(workers, list):
            return "", {}
        candidates = [
            item for item in workers
            if isinstance(item, dict)
            and item.get("runId") == run_id
            and item.get("taskId") == task_id
            and isinstance(item.get("dispatchId"), str)
            and item["dispatchId"] not in known
        ]
        if len(candidates) == 1:
            break
        if len(candidates) > 1:
            return "", {}
        if attempt + 1 < attempts:
            time.sleep(delay_seconds)
    if len(candidates) != 1:
        return "", {}
    candidate = candidates[0]
    dispatch_id = candidate["dispatchId"]
    resource = candidate.get("resource")
    worktree_id = resource.get("worktreeId") if isinstance(resource, dict) else None
    state = candidate.get("workerState")
    if isinstance(worktree_id, str) and isinstance(state, str) and "::" in worktree_id:
        _, worktree_path = worktree_id.split("::", 1)
        if worktree_path:
            return dispatch_id, {
                "worker": {"state": state},
                "worktree": {"id": worktree_id, "path": worktree_path},
            }
    try:
        shown = client.orca(["orchestration", "worker-show", "--dispatch", dispatch_id])
    except CommandError:
        if not isinstance(worktree_id, str) or not isinstance(state, str):
            return "", {}
        selector = worktree_id if worktree_id.startswith("id:") else "id:" + worktree_id
        worktree = client.orca(["worktree", "show", "--worktree", selector]).get("worktree")
        if not isinstance(worktree, dict):
            return "", {}
        shown = {"worker": {"state": state}, "worktree": worktree}
    return dispatch_id, shown


def execute_tasks(
    client: ProcessClient,
    tasks: Sequence[TaskContract],
    workspace: Path,
    gate_check: Callable[[ProcessClient, TaskContract, str], GateReport] = inspect_worktree,
    on_verified: Optional[Callable[[TaskContract, str, str, GateReport], None]] = None,
    max_attempts: int = 3,
    max_waits: int = 4,
    wait_timeout_ms: int = 900000,
) -> PipelineReport:
    ordered = topological(tasks)
    objective = "; ".join(task.objective for task in ordered)
    try:
        run_id = _id(client.orca(["orchestration", "run-create", "--objective", objective]), "run")
    except CommandError as exc:
        return PipelineReport("", (), ("cannot create Orca Run: %s" % exc,))
    if not run_id:
        return PipelineReport("", (), ("Orca run-create response has no Run ID",))

    results: List[TaskExecution] = []
    orca_ids: Dict[str, str] = {}
    run_suffix = "".join(char for char in run_id.lower() if char.isalnum())[-8:] or "run"
    start_timeout_ms = min(max(wait_timeout_ms, 60000), 300000)
    for task in ordered:
        args = ["orchestration", "task-create", "--spec", task.source.read_text(encoding="utf-8")]
        dependencies = [orca_ids[item] for item in task.depends_on]
        if dependencies:
            args += ["--deps", json.dumps(dependencies)]
        try:
            orca_task_id = _id(client.orca(args), "task")
        except CommandError as exc:
            return PipelineReport(run_id, tuple(results), ("cannot create Orca Task %s: %s" % (task.task_id, exc),))
        if not orca_task_id:
            return PipelineReport(run_id, tuple(results), ("task-create response has no Task ID",))
        orca_ids[task.task_id] = orca_task_id

        retry_of = ""
        known_dispatches: set = set()
        for attempt in range(1, max_attempts + 1):
            start_args = [
                "orchestration", "worker-start", "--task", orca_task_id,
                "--worktree", "new-child", "--name", "%s-%s-a%s" % (task.task_id, run_suffix, attempt),
                "--agent", task.agent, "--setup", "run", "--timeout-ms", str(start_timeout_ms),
            ]
            if retry_of:
                start_args += ["--retry-of", retry_of]
            event = None
            delivery_id = ""
            shown: Optional[Dict[str, Any]] = None
            settled_without_delivery = False
            try:
                started = client.orca(start_args, timeout=max(60, start_timeout_ms // 1000 + 30))
                dispatch_id = _id(started, "dispatch")
            except CommandError as exc:
                dispatch_id, shown = _structured_start_receipt(exc)
                try:
                    if dispatch_id:
                        state = _worker_state(shown)
                        worktree_id, worktree_path = _worktree(shown)
                        if not state or not worktree_id or not worktree_path:
                            try:
                                shown = client.orca(["orchestration", "worker-show", "--dispatch", dispatch_id])
                            except CommandError:
                                reconciled_id, reconciled = _reconcile_dispatch(
                                    client, run_id, orca_task_id, known_dispatches,
                                )
                                if reconciled_id != dispatch_id:
                                    raise
                                shown = reconciled
                    else:
                        dispatch_id, shown = _reconcile_dispatch(
                            client, run_id, orca_task_id, known_dispatches,
                        )
                except CommandError:
                    dispatch_id, shown = "", None
                if not dispatch_id or shown is None:
                    results.append(TaskExecution(task.task_id, orca_task_id, "", "", "", None, (str(exc),)))
                    return PipelineReport(run_id, tuple(results), ("worker-start failed and no unique Dispatch was found",))
                state = _worker_state(shown)
                if state in ("succeeded", "failed", "stopped"):
                    event = {
                        "type": "worker_done", "taskId": orca_task_id,
                        "dispatchId": dispatch_id,
                        "outcome": "succeeded" if state == "succeeded" else "failed",
                    }
                    settled_without_delivery = True
                elif state != "ready":
                    results.append(TaskExecution(task.task_id, orca_task_id, dispatch_id, "", "", None, ("reconciled worker state is %s" % (state or "unknown"),)))
                    return PipelineReport(run_id, tuple(results), ("worker-start outcome is not actionable",))
            if not dispatch_id:
                return PipelineReport(run_id, tuple(results), ("worker-start response has no Dispatch ID",))
            known_dispatches.add(dispatch_id)

            if event is None:
                for _ in range(max_waits):
                    delivery = client.orca([
                        "orchestration", "check", "--wait", "--types",
                        "worker_done,escalation,question", "--timeout-ms", str(wait_timeout_ms),
                    ], timeout=max(60, wait_timeout_ms // 1000 + 30))
                    event = _matching_event(delivery, orca_task_id, dispatch_id)
                    if event:
                        delivery_id = _delivery_id(delivery)
                        break
            if not event:
                results.append(TaskExecution(task.task_id, orca_task_id, dispatch_id, "", "", None, ("wait limit reached; worker retained",)))
                return PipelineReport(run_id, tuple(results), ("worker did not settle",))
            if event.get("type") in ("question", "escalation"):
                results.append(TaskExecution(task.task_id, orca_task_id, dispatch_id, "", "", None, ("worker requires coordinator decision",)))
                return PipelineReport(run_id, tuple(results), ("automatic execution paused for decision",))
            if not delivery_id and not settled_without_delivery:
                return PipelineReport(run_id, tuple(results), ("Orca Delivery has no acknowledgment ID",))

            outcome = _field(event, "outcome")
            if outcome != "succeeded":
                _release_worker(client, dispatch_id)
                if delivery_id:
                    client.orca(["orchestration", "check", "--ack", delivery_id])
                retry_of = dispatch_id
                if attempt == max_attempts:
                    results.append(TaskExecution(task.task_id, orca_task_id, dispatch_id, "", "", None, ("worker failed after %s attempts" % attempt,)))
                    return PipelineReport(run_id, tuple(results), ("attempt budget exhausted",))
                continue

            if shown is None:
                shown = client.orca(["orchestration", "worker-show", "--dispatch", dispatch_id])
            worktree_id, worktree_path = _worktree(shown)
            if not worktree_id or not worktree_path:
                results.append(TaskExecution(task.task_id, orca_task_id, dispatch_id, "", "", None, ("worker-show has no worktree identity",)))
                return PipelineReport(run_id, tuple(results), ("cannot inspect worker worktree",))
            gate = gate_check(client, task, worktree_path)
            errors = () if gate.ok else ("independent gate failed",)
            _release_worker(client, dispatch_id)
            try:
                if gate.ok and on_verified:
                    on_verified(task, worktree_path, worktree_id, gate)
            finally:
                if delivery_id:
                    client.orca(["orchestration", "check", "--ack", delivery_id])
            results.append(TaskExecution(task.task_id, orca_task_id, dispatch_id, worktree_id, worktree_path, gate, errors))
            if errors:
                return PipelineReport(run_id, tuple(results), errors)
            break
    return PipelineReport(run_id, tuple(results), ())
