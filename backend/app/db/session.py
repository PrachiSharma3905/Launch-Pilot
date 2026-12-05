"""Database engine, session factory, and lifecycle management."""

import logging
from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and safely close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_projects_user_id_column() -> None:
    """
    Safely add projects.user_id for existing SQLite databases.

    create_all() does not alter existing tables, so we apply a non-destructive
    ALTER TABLE when the column is missing. Existing rows keep NULL user_id.
    """
    try:
        inspector = inspect(engine)
        if "projects" not in inspector.get_table_names():
            return
        columns = {col["name"] for col in inspector.get_columns("projects")}
        if "user_id" in columns:
            return
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE projects ADD COLUMN user_id VARCHAR(64)"))
        logger.info("Added projects.user_id column for authentication ownership.")
    except Exception as exc:  # noqa: BLE001 — schema upgrade must not crash startup
        logger.warning("Could not ensure projects.user_id column: %s", exc)


def _ensure_projects_budget_amount_column() -> None:
    """Safely add projects.budget_amount for existing SQLite databases."""
    try:
        inspector = inspect(engine)
        if "projects" not in inspector.get_table_names():
            return
        columns = {col["name"] for col in inspector.get_columns("projects")}
        if "budget_amount" in columns:
            return
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE projects ADD COLUMN budget_amount FLOAT"))
        logger.info("Added projects.budget_amount column for numeric custom budgets.")
    except Exception as exc:  # noqa: BLE001 — schema upgrade must not crash startup
        logger.warning("Could not ensure projects.budget_amount column: %s", exc)


def _ensure_projects_budget_currency_column() -> None:
    """Safely add projects.budget_currency for existing SQLite databases, defaulting legacy rows to USD."""
    try:
        inspector = inspect(engine)
        if "projects" not in inspector.get_table_names():
            return
        columns = {col["name"] for col in inspector.get_columns("projects")}
        if "budget_currency" not in columns:
            with engine.begin() as conn:
                conn.execute(
                    text("ALTER TABLE projects ADD COLUMN budget_currency VARCHAR(10) NOT NULL DEFAULT 'USD'")
                )
            logger.info("Added projects.budget_currency column defaulting existing projects to USD.")
        with engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE projects SET budget_currency = 'USD' "
                    "WHERE budget_currency IS NULL OR TRIM(budget_currency) = ''"
                )
            )
    except Exception as exc:  # noqa: BLE001 — schema upgrade must not crash startup
        logger.warning("Could not ensure projects.budget_currency column: %s", exc)


def init_db() -> None:
    """Create all tables in the database and seed initial sample data if empty."""
    import app.models.project  # noqa: F401
    import app.models.user  # noqa: F401
    from app.db.seed import seed_initial_projects

    Base.metadata.create_all(bind=engine)
    _ensure_projects_user_id_column()
    _ensure_projects_budget_amount_column()
    _ensure_projects_budget_currency_column()
    with SessionLocal() as db:
        seed_initial_projects(db)
