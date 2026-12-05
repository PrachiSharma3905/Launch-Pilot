"""Execution runner and concurrency manager for the multi-agent orchestrator."""

import logging
import threading
import time
from typing import Any
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.project import Project
from app.orchestration.graph import build_orchestration_graph
from app.orchestration.state import OrchestrationState, sanitize_error, utc_now_iso
from app.services.llm import reset_orchestration_deadline, set_orchestration_deadline

logger = logging.getLogger(__name__)

# Concurrency lock and registry for active project executions
_lock = threading.Lock()
_active_runs: set[str] = set()


def is_project_running(project_id: str) -> bool:
    """Check if a project workflow is currently executing."""
    with _lock:
        return project_id in _active_runs


def acquire_project_run(project_id: str) -> bool:
    """Attempt to register an active run. Returns True if acquired, False if already running."""
    with _lock:
        if project_id in _active_runs:
            return False
        _active_runs.add(project_id)
        return True


def release_project_run(project_id: str) -> None:
    """Release active run registration."""
    with _lock:
        _active_runs.discard(project_id)


def execute_orchestration_sync(
    project_id: str,
    db_factory: Any,
    client: Any | None = None,
) -> OrchestrationState:
    """Execute the full 6-agent workflow synchronously and persist results to SQLite."""
    logger.info("Starting multi-agent orchestration for project: %s", project_id)

    db: Session = db_factory()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise ValueError(f"Project with ID '{project_id}' not found.")

        # Prepare initial workflow state
        settings = get_settings()
        global_timeout_sec = int(settings.orchestrator_timeout_seconds)
        deadline_monotonic = time.monotonic() + float(global_timeout_sec)
        started_at = utc_now_iso()
        project_dict = project.to_dict()

        initial_state: OrchestrationState = {
            "project_id": project_id,
            "project_info": project_dict,
            "execution_status": "in_progress",
            "current_agent": "ceo",
            "progress": 0,
            "completed_agents": [],
            "error": None,
            "failed_agent": None,
            "started_at": started_at,
            "completed_at": None,
            "client": client,
            "deadline_monotonic": deadline_monotonic,
            "orchestrator_timeout_seconds": global_timeout_sec,
        }

        # Only reuse existing agent outputs when resuming a failed or partial run.
        # Projects in "Ready" status without _orchestration metadata (e.g. legacy placeholder
        # payloads) must run all 6 specialist agents cleanly from scratch.
        current_outputs = dict(project.agent_outputs or {})
        is_resumable_run = ("_orchestration" in current_outputs) or (project.execution_status == "failed")
        existing_completed: list[str] = []
        if is_resumable_run:
            for agent_key in ["ceo", "market", "product", "architecture", "marketing", "finance"]:
                val = current_outputs.get(agent_key)
                if isinstance(val, dict) and len(val) >= 2:
                    initial_state[agent_key] = val
                    existing_completed.append(agent_key)
        else:
            for agent_key in ["ceo", "market", "product", "architecture", "marketing", "finance"]:
                current_outputs.pop(agent_key, None)

        first_pending = "ceo"
        for agent_key in ["ceo", "market", "product", "architecture", "marketing", "finance"]:
            if agent_key not in existing_completed:
                first_pending = agent_key
                break

        if existing_completed:
            initial_state["completed_agents"] = existing_completed
            initial_state["current_agent"] = first_pending
            initial_state["progress"] = int((len(existing_completed) / 6.0) * 100)

        # Update initial state in DB
        project.execution_status = "in_progress"
        current_outputs["_orchestration"] = {
            "status": "in_progress",
            "current_agent": first_pending,
            "progress": int((len(existing_completed) / 6.0) * 100),
            "completed_agents": existing_completed,
            "error": None,
            "failed_agent": None,
            "started_at": started_at,
            "completed_at": None,
        }
        project.agent_outputs = current_outputs
        db.commit()

    finally:
        db.close()

    # Stream LangGraph state graph updates and persist each node incrementally
    final_state: OrchestrationState = dict(initial_state)  # type: ignore[assignment]
    deadline_token = set_orchestration_deadline(deadline_monotonic)
    try:
        compiled_graph = build_orchestration_graph()
        for event in compiled_graph.stream(initial_state, stream_mode="updates"):
            if not isinstance(event, dict):
                continue
            for _node_name, node_update in event.items():
                if not isinstance(node_update, dict) or not node_update:
                    continue
                final_state.update(node_update)
                _persist_orchestration_state(project_id, db_factory, final_state)

            if (
                not final_state.get("error")
                and final_state.get("execution_status") not in ("completed", "failed")
                and time.monotonic() >= deadline_monotonic
            ):
                active_agent = final_state.get("current_agent") or "system"
                final_state["execution_status"] = "failed"
                final_state["failed_agent"] = active_agent
                final_state["error"] = (
                    f"Workflow exceeded the global orchestration timeout ({global_timeout_sec}s). "
                    "Completed agent outputs were preserved."
                )
                final_state["completed_at"] = utc_now_iso()
                break
    except Exception as exc:
        safe_err = sanitize_error(exc)
        logger.error("Unhandled graph crash for project %s: %s", project_id, exc)
        final_state = {
            "project_id": project_id,
            "project_info": project_dict,
            "execution_status": "failed",
            "current_agent": None,
            "progress": 0,
            "completed_agents": [],
            "error": safe_err,
            "failed_agent": "system",
            "started_at": started_at,
            "completed_at": utc_now_iso(),
        }
    finally:
        reset_orchestration_deadline(deadline_token)

    # Persist final outputs and execution status into database
    try:
        _persist_orchestration_state(project_id, db_factory, final_state)
        logger.info(
            "Completed orchestration for project %s with status '%s'",
            project_id,
            final_state.get("execution_status", "failed"),
        )
    finally:
        release_project_run(project_id)

    return final_state


def _persist_orchestration_state(
    project_id: str,
    db_factory: Any,
    state: OrchestrationState,
) -> None:
    """Persist intermediate or final orchestration outputs and status to SQLite."""
    db_save: Session = db_factory()
    try:
        proj_to_update = db_save.query(Project).filter(Project.id == project_id).first()
        if proj_to_update:
            proj_to_update.execution_status = state.get("execution_status", "failed")

            merged_outputs = dict(proj_to_update.agent_outputs or {})
            for agent_key in ["ceo", "market", "product", "architecture", "marketing", "finance"]:
                if state.get(agent_key):
                    merged_outputs[agent_key] = state[agent_key]

            merged_outputs["_orchestration"] = {
                "status": state.get("execution_status", "failed"),
                "current_agent": state.get("current_agent"),
                "progress": state.get("progress", 0),
                "completed_agents": state.get("completed_agents", []),
                "error": state.get("error"),
                "failed_agent": state.get("failed_agent"),
                "started_at": state.get("started_at"),
                "completed_at": state.get("completed_at"),
            }

            proj_to_update.agent_outputs = merged_outputs
            db_save.commit()
    finally:
        db_save.close()


def get_project_status_details(project: Project) -> dict[str, Any]:
    """Extract progress, current agent, and error details for status endpoint."""
    meta = (project.agent_outputs or {}).get("_orchestration", {})
    return {
        "id": project.id,
        "status": project.execution_status,
        "execution_status": project.execution_status,
        "current_agent": meta.get("current_agent"),
        "progress": meta.get("progress", 100 if project.execution_status == "completed" else 0),
        "completed_agents": meta.get("completed_agents", []),
        "error": meta.get("error"),
        "failed_agent": meta.get("failed_agent"),
        "started_at": meta.get("started_at"),
        "completed_at": meta.get("completed_at"),
    }
