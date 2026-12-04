"""SQLAlchemy model for startup projects."""

from datetime import datetime, timezone
import uuid
from typing import Any
from sqlalchemy import Column, JSON, String, Text

from app.db.session import Base


class Project(Base):
    """Represents a startup venture project and its agent blueprints."""

    __tablename__ = "projects"

    id = Column(String(64), primary_key=True, index=True, default=lambda: f"proj-{uuid.uuid4().hex[:10]}")
    name = Column(String(255), nullable=False)
    startup_idea = Column(Text, nullable=False)
    industry = Column(String(100), nullable=False, default="Other")
    target_audience = Column(String(255), nullable=False, default="")
    platform = Column(String(100), nullable=False, default="Web Application (SaaS)")
    budget = Column(String(100), nullable=False, default="")
    created_at = Column(
        String(50),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    )
    execution_status = Column(String(50), nullable=False, default="Ready")
    agent_outputs = Column(JSON, nullable=False, default=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert the project model instance to a dictionary with both naming conventions."""
        data = {
            "id": self.id,
            "name": self.name,
            "title": self.name,
            "startup_idea": self.startup_idea,
            "idea": self.startup_idea,
            "industry": self.industry,
            "target_audience": self.target_audience,
            "targetAudience": self.target_audience,
            "platform": self.platform,
            "budget": self.budget,
            "created_at": self.created_at,
            "createdAt": self.created_at,
            "execution_status": self.execution_status,
            "status": self.execution_status,
            "agent_outputs": self.agent_outputs or {},
            "blueprint": self.agent_outputs or {},
            "is_demo": bool(self.id.startswith("proj-demo") or self.id in ["proj-fleetai-991", "proj-medscribe-102", "proj-legalclauser-204"]),
            "isDemo": bool(self.id.startswith("proj-demo") or self.id in ["proj-fleetai-991", "proj-medscribe-102", "proj-legalclauser-204"]),
        }
        return data
