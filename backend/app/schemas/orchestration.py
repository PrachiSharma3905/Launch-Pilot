"""Pydantic schemas for workflow execution and progress status."""

from typing import Optional
from pydantic import BaseModel, Field


class ProjectRunResponse(BaseModel):
    """Response payload when starting a workflow run."""

    id: str
    status: str
    message: str


class ProjectStatusResponse(BaseModel):
    """Response payload when querying run progress."""

    id: str
    status: str
    execution_status: str
    current_agent: Optional[str] = None
    progress: int = Field(default=0, ge=0, le=100)
    completed_agents: list[str] = Field(default_factory=list)
    error: Optional[str] = None
    failed_agent: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
