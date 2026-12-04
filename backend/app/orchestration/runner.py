"""Execution runner and concurrency manager for the multi-agent orchestrator."""

import logging
import threading
from typing import Any
from sqlalchemy.orm import Session

from app.models.project import Project
from app.orchestration.graph import build_orchestration_graph
from app.orchestration.state import OrchestrationState, sanitize_error, utc_now_iso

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
        }

        # Check existing outputs if this is a retry of a failed or partial workflow
        current_outputs = dict(project.agent_outputs or {})
        existing_completed = []
        for agent_key in ["ceo", "market", "product", "architecture", "marketing", "finance"]:
            val = current_outputs.get(agent_key)
            if isinstance(val, dict) and len(val) >= 2:
                initial_state[agent_key] = val
                existing_completed.append(agent_key)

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

    # Compile and invoke LangGraph state graph
    final_state: OrchestrationState
    try:
        compiled_graph = build_orchestration_graph()
        final_state = compiled_graph.invoke(initial_state)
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

    # Persist final outputs and execution status into database
    db_save: Session = db_factory()
    try:
        proj_to_update = db_save.query(Project).filter(Project.id == project_id).first()
        if proj_to_update:
            proj_to_update.execution_status = final_state.get("execution_status", "failed")

            merged_outputs = dict(proj_to_update.agent_outputs or {})
            for agent_key in ["ceo", "market", "product", "architecture", "marketing", "finance"]:
                if final_state.get(agent_key):
                    merged_outputs[agent_key] = final_state[agent_key]

            merged_outputs["_orchestration"] = {
                "status": final_state.get("execution_status", "failed"),
                "current_agent": final_state.get("current_agent"),
                "progress": final_state.get("progress", 0),
                "completed_agents": final_state.get("completed_agents", []),
                "error": final_state.get("error"),
                "failed_agent": final_state.get("failed_agent"),
                "started_at": final_state.get("started_at"),
                "completed_at": final_state.get("completed_at"),
            }

            proj_to_update.agent_outputs = merged_outputs
            db_save.commit()
            logger.info(
                "Completed orchestration for project %s with status '%s'",
                project_id,
                proj_to_update.execution_status,
            )
    finally:
        db_save.close()
        release_project_run(project_id)

    return final_state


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
