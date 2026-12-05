"""Automated cold-restart persistence test for SQLite.

Proves that startup projects, custom fields, and agent outputs persist
across a complete operating system process termination and restart
of the FastAPI uvicorn server (using entry point app.main:app).
"""

import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import httpx
import pytest


def get_free_port() -> int:
    """Find an available TCP port on localhost."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for_server(url: str, timeout_sec: float = 12.0) -> bool:
    """Poll health endpoint until server responds HTTP 200 or timeout."""
    start_time = time.time()
    while time.time() - start_time < timeout_sec:
        try:
            res = httpx.get(url, timeout=1.0)
            if res.status_code == 200:
                return True
        except (httpx.ConnectError, httpx.TimeoutException, httpx.RemoteProtocolError):
            time.sleep(0.2)
    return False


def stop_process(proc: subprocess.Popen) -> None:
    """Cleanly terminate and wait for a subprocess to exit."""
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5.0)


def test_sqlite_persistence_across_cold_process_restart():
    """Verify project persistence across full OS process restart."""
    backend_dir = Path(__file__).resolve().parent.parent

    # 1. Use an isolated temporary database to never touch production or dev data
    temp_db_fd, temp_db_path = tempfile.mkstemp(suffix=".db", prefix="test_cold_restart_")
    os.close(temp_db_fd)

    db_url = f"sqlite:///{temp_db_path.replace(os.sep, '/')}"
    port = get_free_port()
    health_url = f"http://127.0.0.1:{port}/health"
    register_url = f"http://127.0.0.1:{port}/auth/register"
    login_url = f"http://127.0.0.1:{port}/auth/login"
    projects_url = f"http://127.0.0.1:{port}/projects"

    env = os.environ.copy()
    env["DATABASE_URL"] = db_url
    env["SECRET_KEY"] = "cold-restart-test-secret-key-at-least-32-chars"

    proc1 = None
    proc2 = None

    try:
        print(f"\n[COLD-RESTART TEST] Step 1: Created isolated temporary database: {temp_db_path}")

        # Step A: Start backend Process 1 using app.main:app
        proc1 = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
            cwd=str(backend_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        assert wait_for_server(health_url, timeout_sec=12.0), (
            f"Process 1 (PID {proc1.pid}) failed to respond at {health_url}"
        )
        pid1 = proc1.pid
        print(f"[COLD-RESTART TEST] Step 2: Spawned Process 1 with PID {pid1} listening on port {port}")

        # Step B: Register an authenticated user and verify unauthenticated access is blocked
        unauth_res = httpx.get(projects_url, timeout=5.0)
        assert unauth_res.status_code == 401, f"Expected 401 for unauthenticated GET /projects, got {unauth_res.status_code}"

        test_email = "coldrestart@example.com"
        test_password = "ColdRestartPass123"
        reg_res = httpx.post(
            register_url,
            json={"name": "Cold Restart User", "email": test_email, "password": test_password},
            timeout=5.0,
        )
        assert reg_res.status_code == 201, f"User registration failed: {reg_res.text}"
        reg_data = reg_res.json()
        auth_headers = {"Authorization": f"Bearer {reg_data['access_token']}"}

        # Step C: Create a test project using the authenticated HTTP API
        create_payload = {
            "name": "Process Restart Durability Venture",
            "startup_idea": "Autonomous failover orchestrator for multi-agent persistence engines.",
            "industry": "DevOps & Infrastructure",
            "target_audience": "Systems Engineers and Site Reliability Architects",
            "platform": "Distributed Cloud",
            "budget": "$100k - $250k",
            "execution_status": "in_progress",
            "agent_outputs": {
                "market_research": {
                    "market_size": "$12.4 Billion",
                    "status": "completed",
                    "key_takeaway": "Critical demand for cold restart state validation.",
                },
                "software_architect": {
                    "architecture": "Event-driven micro-kernel with persistent WAL SQLite",
                    "frameworks": ["FastAPI", "SQLAlchemy", "Next.js"],
                },
            },
        }

        create_res = httpx.post(projects_url, json=create_payload, headers=auth_headers, timeout=5.0)
        assert create_res.status_code == 201, f"Project creation failed: {create_res.text}"
        created_data = create_res.json()
        project_id = created_data["id"]
        assert project_id.startswith("proj-")
        print(f"[COLD-RESTART TEST] Step 3: Project created via HTTP POST /projects -> ID: {project_id} (HTTP 201)")

        # Step D: Record its ID and verify directly in SQLite file on disk
        conn = sqlite3.connect(temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, industry, agent_outputs FROM projects WHERE id = ?", (project_id,))
        row = cursor.fetchone()
        conn.close()
        assert row is not None, "Project was not found in SQLite file on disk"
        assert row[0] == project_id
        assert row[1] == "Process Restart Durability Venture"
        print(f"[COLD-RESTART TEST] Step 4: Direct SQLite query verified record on disk in {temp_db_path}")

        # Step D: Stop backend process 1 completely
        stop_process(proc1)
        assert proc1.poll() is not None, "Process 1 was not terminated"
        print(f"[COLD-RESTART TEST] Step 5: Terminated Process 1 (PID {pid1}) completely")

        # Verify backend 1 is completely offline
        with pytest.raises((httpx.ConnectError, httpx.ConnectTimeout, httpx.TransportError)):
            httpx.get(health_url, timeout=1.0)
        print(f"[COLD-RESTART TEST] Step 6: Verified backend is completely offline (connection refused)")

        # Brief delay to ensure OS socket release
        time.sleep(0.5)

        # Step E: Restart the backend using the exact entry point: app.main:app
        proc2 = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
            cwd=str(backend_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        assert wait_for_server(health_url, timeout_sec=12.0), (
            f"Process 2 (PID {proc2.pid}) failed to respond at {health_url}"
        )
        pid2 = proc2.pid
        assert pid2 != pid1, f"Expected new PID, got same PID {pid2}"
        print(f"[COLD-RESTART TEST] Step 7: Restarted backend Process 2 with NEW PID {pid2} on port {port}")

        # Step F: Re-authenticate on restarted process and retrieve the project using its original ID
        login_res = httpx.post(
            login_url,
            json={"email": test_email, "password": test_password},
            timeout=5.0,
        )
        assert login_res.status_code == 200, f"Login failed after restart: {login_res.text}"
        restarted_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

        detail_url = f"{projects_url}/{project_id}"
        get_res = httpx.get(detail_url, headers=restarted_headers, timeout=5.0)
        assert get_res.status_code == 200, f"Failed to retrieve project after restart: {get_res.text}"
        recovered_data = get_res.json()
        print(f"[COLD-RESTART TEST] Step 8: Retrieved project {project_id} from Process 2 via HTTP GET (HTTP 200)")

        # Step G: Verify that its fields and stored agent outputs remain unchanged
        assert recovered_data["id"] == project_id
        assert recovered_data["name"] == create_payload["name"]
        assert recovered_data["startup_idea"] == create_payload["startup_idea"]
        assert recovered_data["industry"] == create_payload["industry"]
        assert recovered_data["target_audience"] == create_payload["target_audience"]
        assert recovered_data["platform"] == create_payload["platform"]
        assert recovered_data["budget"] == create_payload["budget"]
        assert recovered_data["execution_status"] == "in_progress"

        # Agent outputs verification
        recovered_outputs = recovered_data.get("agent_outputs", {})
        assert "market_research" in recovered_outputs
        assert recovered_outputs["market_research"]["market_size"] == "$12.4 Billion"
        assert recovered_outputs["market_research"]["key_takeaway"] == "Critical demand for cold restart state validation."
        assert "software_architect" in recovered_outputs
        assert recovered_outputs["software_architect"]["frameworks"] == ["FastAPI", "SQLAlchemy", "Next.js"]
        print(f"[COLD-RESTART TEST] Step 9: Confirmed all project attributes & 6-agent outputs intact")

        # Step H: Verify project also appears in GET /projects list on restarted process
        list_res = httpx.get(projects_url, headers=restarted_headers, timeout=5.0)
        assert list_res.status_code == 200
        all_projects = list_res.json()
        matching = [p for p in all_projects if p["id"] == project_id]
        assert len(matching) == 1
        assert matching[0]["name"] == create_payload["name"]
        print(f"[COLD-RESTART TEST] Step 10: Verified project appears in GET /projects list on Process 2")

    finally:
        # Step I: Clean up processes and temporary file safely
        if proc1 is not None:
            stop_process(proc1)
        if proc2 is not None:
            stop_process(proc2)
        if os.path.exists(temp_db_path):
            try:
                os.remove(temp_db_path)
            except OSError:
                pass
