# LaunchPilot AI

Full-stack agentic platform that turns a natural-language startup idea into a structured blueprint. Six specialist agents (CEO, Market Research, Product Designer, Software Architect, Marketing, Financial Planning) run through a LangGraph orchestrator.

Semester 7 CSE (Artificial Intelligence) project.

## Tech stack

| Layer | Choice |
| --- | --- |
| Frontend | Next.js 16 (App Router), TypeScript, Tailwind CSS, Lucide Icons |
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, SQLite (`launchpilot.db`) |
| Agents (Target) | LangGraph + Google Gemini API |
| Reports (Target) | ReportLab (PDF) |

Frontend and backend live in separate directories. The browser never receives the Gemini API key.

## Repository layout

```
LaunchPilot/
  frontend/          Next.js app (connected to FastAPI)
    src/
      app/           App Router pages (Landing, Dashboard, New Project, Results)
      components/    Navbar, Sidebar, HealthBadge, ThemeProvider, ThemeToggle
      types/         TypeScript interfaces for Projects & 6 Agent Blueprints
      lib/           FastAPI health & projects API client
      data/          Initial sample blueprint datasets
  backend/           FastAPI + SQLite + LangGraph
    app/
      api/           HTTP routes (GET /health, POST/GET/DELETE /projects)
      db/            Engine, session factory, SQLite init & seed helpers
      models/        SQLAlchemy entity models (Project)
      schemas/       Pydantic I/O models & validation
      agents/        Specialist agent modules (stubs)
      orchestration/ LangGraph graph and shared state (stubs)
      prompts/       Agent prompt templates (stubs)
      services/      Gemini client, run manager (stubs)
      reports/       Blueprint assembly + PDF (stubs)
    tests/           pytest test suite
```

## Prerequisites

- Node.js 20+
- Python 3.11+
- A Google Gemini API key (server-side only)

## Quick Start: Running Both Applications

### 1. Backend (FastAPI)

```bash
cd backend
.\.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

Verify backend health at: [http://localhost:8000/health](http://localhost:8000/health)

### 2. Frontend (Next.js)

In a new terminal window:

```bash
cd frontend
npm install
npm run dev
```

Open the dashboard and web interface at: [http://localhost:3000](http://localhost:3000)

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Service health status check |
| `POST` | `/projects` | Create and validate a new startup venture in SQLite |
| `GET` | `/projects` | List all saved startup ventures (newest first) |
| `GET` | `/projects/{id}` | Retrieve details and 6-agent blueprints for a specific venture |
| `DELETE` | `/projects/{id}` | Delete a venture by ID |

*(Routes are also accessible via `/api/projects`)*

## Available Frontend Pages

1. **Landing Page (`/`)**: Startup idea input box with sample suggestion pills, "Get Started" CTA, 6-agent feature grid, and live FastAPI connection status.
2. **Dashboard (`/dashboard`)**: Projects list loaded from `GET /projects`, metric cards, industry filter, search bar, and "Create Project" action.
3. **Startup Creation Form (`/projects/new`)**: Validates input and persists directly to SQLite via `POST /projects`.
4. **Project Results Page (`/projects/[id]`)**: Fetches project details from `GET /projects/{id}` with 6 specialized tabs:
   - **CEO Agent**: Executive Summary, Problem/Solution, Value Props, Quarterly OKRs, Risk Matrix.
   - **Market Research**: TAM / SAM / SOM market sizing, Customer Personas, Competitor Matrix, Tailwinds.
   - **Product Designer**: Product Philosophy, MVP Feature Scope, User Journey Map, V2 Roadmap.
   - **Software Architect**: Production Tech Stack, High-Level Architecture, Microservices, DB Schemas, Security.
   - **Marketing Agent**: Positioning, GTM Approach, Channels & Unit CAC, 0-90 Day Launch Timeline.
   - **Financial Planning**: Monetization, Pricing Tiers, Unit Economics, 12-Month Pro-Forma Projections, Runway.

## Testing & Verification

### Backend Tests
```bash
cd backend
.\.venv\Scripts\python.exe -m pytest
```

### Frontend Build
```bash
cd frontend
npm run build
```

## Security

- Store secrets only in environment variables.
- `frontend/.env.example` contains only `NEXT_PUBLIC_API_URL`.
- Agent outputs are AI-generated unless a claim is explicitly labeled otherwise. Sources are never fabricated.

## Status

See `PROJECT_STATUS.md` for completed work and the next task, and `IMPLEMENTATION_CHECKLIST.md` for the full build sequence.
