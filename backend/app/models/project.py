"""SQLAlchemy model for startup projects."""

from datetime import datetime, timezone
import uuid
from typing import Any
from sqlalchemy import Column, Float, ForeignKey, JSON, String, Text

from app.db.session import Base

DEMO_PROJECT_IDS = frozenset(
    {
        "proj-fleetai-991",
        "proj-medscribe-102",
        "proj-legalclauser-204",
        "proj-demo-mediconnect-301",
        "proj-demo-cropsense-302",
        "proj-demo-tripmate-303",
    }
)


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
    budget_amount = Column(Float, nullable=True)
    budget_currency = Column(String(10), nullable=False, default="USD")
    created_at = Column(
        String(50),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    )
    execution_status = Column(String(50), nullable=False, default="Ready")
    agent_outputs = Column(JSON, nullable=False, default=dict)
    # Nullable for legacy/seed rows; ownership is enforced at the API layer.
    user_id = Column(String(64), ForeignKey("users.id"), nullable=True, index=True)

    def is_demo_project(self) -> bool:
        """Return True for shared demonstration / seed projects."""
        return bool(self.id.startswith("proj-demo") or self.id in DEMO_PROJECT_IDS)

    def to_dict(self) -> dict[str, Any]:
        """Convert the project model instance to a dictionary with both naming conventions."""
        demo = self.is_demo_project()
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
            "budget_amount": self.budget_amount,
            "budgetAmount": self.budget_amount,
            "budget_currency": (self.budget_currency or "USD").upper(),
            "budgetCurrency": (self.budget_currency or "USD").upper(),
            "created_at": self.created_at,
            "createdAt": self.created_at,
            "execution_status": self.execution_status,
            "status": self.execution_status,
            "agent_outputs": self.agent_outputs or {},
            "blueprint": self.agent_outputs or {},
            "is_demo": demo,
            "isDemo": demo,
            "user_id": self.user_id,
            "userId": self.user_id,
        }
        return data
