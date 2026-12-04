"""Helpers for demo project detection and project authorization."""

from app.models.project import DEMO_PROJECT_IDS, Project
from app.models.user import User

__all__ = [
    "DEMO_PROJECT_IDS",
    "is_demo_project",
    "is_demo_project_id",
    "user_can_read_project",
    "user_can_write_project",
]


def is_demo_project(project: Project) -> bool:
    """Return True if the project is a shared demonstration / seed project."""
    return project.is_demo_project()


def is_demo_project_id(project_id: str) -> bool:
    """Return True if a project ID refers to a demonstration project."""
    return project_id.startswith("proj-demo") or project_id in DEMO_PROJECT_IDS


def user_can_read_project(user: User, project: Project) -> bool:
    """Authenticated users may read their own projects and all demos."""
    if is_demo_project(project):
        return True
    return project.user_id == user.id


def user_can_write_project(user: User, project: Project) -> bool:
    """
    Write/delete/run are allowed only for the project owner.

    Demo projects are always read-only for regular users.
    """
    if is_demo_project(project):
        return False
    return project.user_id == user.id
