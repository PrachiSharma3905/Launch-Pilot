"""API routes for startup projects CRUD operations."""

from datetime import datetime, timezone
import logging
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response, status
from pydantic import ValidationError
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import SessionLocal, get_db
from app.models.project import DEMO_PROJECT_IDS, Project
from app.models.project_access import user_can_read_project, user_can_write_project
from app.models.user import User
from app.orchestration import (
    acquire_project_run,
    execute_orchestration_sync,
    get_project_status_details,
    is_project_running,
)
from app.reports.pdf_generator import extract_blueprint_payload, generate_project_pdf
from app.schemas.agent_blueprints import ConsolidatedProjectBlueprint
from app.schemas.orchestration import (
    ProjectRunResponse,
    ProjectStatusResponse,
)
from app.schemas.project import (
    ProjectCreate,
    ProjectDeleteResponse,
    ProjectResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["projects"])


def _get_accessible_project_or_404(
    project_id: str,
    db: Session,
    current_user: User,
    *,
    require_write: bool = False,
) -> Project:
    """Load a project and enforce read or write authorization."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID '{project_id}' was not found.",
        )

    # Hide existence of other users' private projects with a 404.
    if not user_can_read_project(current_user, project):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID '{project_id}' was not found.",
        )

    # Demo projects are visible but read-only for regular users.
    if require_write and not user_can_write_project(current_user, project):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demonstration projects are read-only.",
        )

    return project


@router.post(
    "/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new startup project",
)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Create a new startup project owned by the authenticated user."""
    try:
        project_id = f"proj-{uuid.uuid4().hex[:10]}"
        now_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        new_project = Project(
            id=project_id,
            name=payload.name,
            startup_idea=payload.startup_idea,
            industry=payload.industry,
            target_audience=payload.target_audience,
            platform=payload.platform,
            budget=payload.budget,
            budget_amount=payload.budget_amount,
            budget_currency=payload.budget_currency,
            created_at=now_date,
            execution_status=payload.execution_status,
            agent_outputs=payload.agent_outputs or {},
            user_id=current_user.id,
        )

        db.add(new_project)
        db.commit()
        db.refresh(new_project)
        return new_project.to_dict()

    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Failed to create project in database: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save project to the database.",
        ) from exc


@router.get(
    "/projects",
    response_model=list[ProjectResponse],
    summary="List saved startup projects for the current user",
)
def list_projects(
    simulate_error: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[dict]:
    """List the current user's projects plus shared demonstration projects."""
    if simulate_error:
        logger.warning("Simulated HTTP 500 error triggered on GET /projects")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Simulated backend service fault: internal database failure (HTTP 500).",
        )
    try:
        projects = (
            db.query(Project)
            .filter(
                or_(
                    Project.user_id == current_user.id,
                    Project.id.in_(list(DEMO_PROJECT_IDS)),
                    Project.id.like("proj-demo%"),
                )
            )
            .order_by(Project.created_at.desc(), Project.id.desc())
            .all()
        )
        return [p.to_dict() for p in projects]
    except SQLAlchemyError as exc:
        logger.error("Failed to list projects from database: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch projects from the database.",
        ) from exc


@router.get(
    "/projects/{id}",
    response_model=ProjectResponse,
    summary="Retrieve a specific project by ID",
)
def get_project(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Retrieve details and agent blueprints of an accessible project."""
    try:
        project = _get_accessible_project_or_404(id, db, current_user, require_write=False)
        return project.to_dict()
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        logger.error("Failed to fetch project '%s': %s", id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to query project from the database.",
        ) from exc


@router.delete(
    "/projects/{id}",
    response_model=ProjectDeleteResponse,
    summary="Delete a startup project by ID",
)
def delete_project(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Delete a project owned by the authenticated user (demos are protected)."""
    try:
        project = _get_accessible_project_or_404(id, db, current_user, require_write=True)
        db.delete(project)
        db.commit()
        return {
            "status": "deleted",
            "id": id,
            "message": "Project deleted successfully",
        }
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Failed to delete project '%s': %s", id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete project from the database.",
        ) from exc


@router.post(
    "/projects/{id}/run",
    response_model=ProjectRunResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Start multi-agent orchestration workflow for a project",
)
def run_project_workflow(
    id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Trigger the sequential 6-agent LangGraph orchestration pipeline."""
    project = _get_accessible_project_or_404(id, db, current_user, require_write=True)

    # Concurrency check: prevent duplicate runs for the same project
    if is_project_running(id) or project.execution_status == "in_progress":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Project '{id}' is already executing.",
        )

    acquired = acquire_project_run(id)
    if not acquired:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Project '{id}' is already executing.",
        )

    # Mark as in_progress immediately
    project.execution_status = "in_progress"
    db.commit()

    # Dispatch to background task runner using thread-safe SessionLocal
    background_tasks.add_task(
        execute_orchestration_sync,
        project_id=id,
        db_factory=SessionLocal,
    )

    return {
        "id": id,
        "status": "in_progress",
        "message": f"Multi-agent orchestration workflow started for project '{id}'.",
    }


@router.get(
    "/projects/{id}/status",
    response_model=ProjectStatusResponse,
    summary="Get workflow execution status and progress for a project",
)
def get_project_run_status(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Retrieve the live progress and agent completion status of a project."""
    project = _get_accessible_project_or_404(id, db, current_user, require_write=False)
    return get_project_status_details(project)


@router.get(
    "/projects/{id}/export",
    summary="Export consolidated project blueprint as a publication-ready PDF",
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "Downloadable PDF document of the venture blueprint.",
        },
        400: {"description": "Project execution incomplete or agent outputs missing/malformed."},
        404: {"description": "Project not found."},
    },
)
def export_project_pdf(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Export the validated multi-agent venture blueprint for a completed project as a PDF."""
    # Export is a read operation — allowed for own projects and demos.
    project = _get_accessible_project_or_404(id, db, current_user, require_write=False)

    # Reject projects whose workflow has not completed successfully
    if project.execution_status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Project '{id}' workflow has not completed successfully (current status: '{project.execution_status}'). "
                "Only successfully completed blueprints can be exported as PDF."
            ),
        )

    # Reject projects with missing or malformed agent outputs (excluding internal metadata like _orchestration)
    raw_outputs = extract_blueprint_payload(project.agent_outputs)
    try:
        ConsolidatedProjectBlueprint.model_validate(raw_outputs)
    except ValidationError as val_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Project '{id}' cannot be exported because required agent blueprint outputs are missing or malformed: {val_err}",
        )

    try:
        pdf_bytes = generate_project_pdf(project.to_dict())
    except Exception as exc:
        logger.error("Failed to generate PDF for project '%s': %s", id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate PDF report for project.",
        ) from exc

    # Sanitize filename for Content-Disposition header
    safe_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in project.name).strip("_")
    filename = f"{safe_name or id}_Blueprint.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(pdf_bytes)),
        },
    )
