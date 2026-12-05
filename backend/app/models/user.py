"""SQLAlchemy model for authenticated application users."""

from datetime import datetime, timezone
import uuid
from typing import Any

from sqlalchemy import Column, String, Text

from app.db.session import Base


class User(Base):
    """Registered LaunchPilot user account."""

    __tablename__ = "users"

    id = Column(String(64), primary_key=True, index=True, default=lambda: f"user-{uuid.uuid4().hex[:12]}")
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(Text, nullable=False)
    created_at = Column(
        String(50),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )

    def to_dict(self) -> dict[str, Any]:
        """Public user representation (never includes password)."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "created_at": self.created_at,
        }
