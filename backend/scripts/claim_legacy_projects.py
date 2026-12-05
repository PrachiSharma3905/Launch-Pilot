"""Safe one-time migration script to assign legacy (user_id IS NULL) non-demo projects to a user.

Usage (dry-run by default — makes no changes unless --apply is passed):
    cd backend
    .\\.venv\\Scripts\\python.exe scripts/claim_legacy_projects.py --email owner@example.com
    .\\.venv\\Scripts\\python.exe scripts/claim_legacy_projects.py --email owner@example.com --apply
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import SessionLocal, init_db
from app.models.project import Project
from app.models.project_access import is_demo_project
from app.models.user import User


def claim_legacy_projects(email: str, *, apply: bool = False) -> int:
    """Assign non-demo projects with user_id IS NULL to the specified user account."""
    init_db()
    normalized_email = email.lower().strip()

    with SessionLocal() as db:
        user = db.query(User).filter(User.email == normalized_email).first()
        if user is None:
            print(f"ERROR: No user account found with email '{normalized_email}'.")
            print("Register the account first via /signup or POST /auth/register, then re-run.")
            return 1

        unowned_projects = (
            db.query(Project)
            .filter(Project.user_id.is_(None))
            .order_by(Project.created_at.desc(), Project.id.asc())
            .all()
        )
        eligible = [p for p in unowned_projects if not is_demo_project(p)]
        skipped_demos = [p for p in unowned_projects if is_demo_project(p)]

        print(f"Target owner: {user.name} <{user.email}> (id={user.id})")
        print(f"Demo projects preserved with user_id=NULL: {len(skipped_demos)}")
        print(f"Eligible legacy non-demo projects (user_id IS NULL): {len(eligible)}")

        for proj in eligible:
            print(f"  - {proj.id}: {proj.name} [{proj.execution_status}]")

        if not eligible:
            print("Nothing to update.")
            return 0

        if not apply:
            print("\nDRY RUN: No database changes were written.")
            print("Re-run with --apply to commit ownership assignment.")
            return 0

        for proj in eligible:
            proj.user_id = user.id
        db.commit()
        print(f"\nAPPLIED: Assigned {len(eligible)} legacy project(s) to {user.email}.")
        return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Assign legacy non-demo projects (user_id IS NULL) to a registered user."
    )
    parser.add_argument(
        "--email",
        required=True,
        help="Email address of the target registered LaunchPilot user.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Persist changes to the database. Without this flag, runs in dry-run mode.",
    )
    args = parser.parse_args()
    return claim_legacy_projects(args.email, apply=args.apply)


if __name__ == "__main__":
    raise SystemExit(main())
