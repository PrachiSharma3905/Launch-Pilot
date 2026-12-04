# LaunchPilot AI — Implementation Checklist

Work incrementally. Check an item only after it is implemented and appropriately tested.

## 0. Project bootstrap

- [x] Inspect empty workspace
- [x] Create frontend/backend directory layout
- [x] Add README.md, PROJECT_STATUS.md, this checklist
- [x] Add `.env.example` files and `.gitignore`
- [x] Scaffold Next.js + TypeScript + Tailwind frontend
- [x] Scaffold FastAPI backend app entrypoint and settings
- [x] Backend pytest harness (`tests/test_health.py` passing)
- [x] Frontend lint/build harness (`npm run build` succeeds with 9 static routes)

## 1. Backend foundation

- [x] Pydantic settings loaded from environment
- [x] FastAPI app with CORS and `/health` (`{"status": "ok"}`)
- [x] Global API error handlers
- [x] SQLAlchemy models + SQLite engine/session
- [x] Typed request/response schemas
- [x] Projects CRUD API (create, list, get, delete)

## 2. Frontend foundation

- [x] Landing page
- [x] App shell (sidebar, light/dark mode)
- [x] Idea submission form (idea, industry, audience, budget, platforms)
- [x] Dashboard placeholder wired to health + projects APIs
- [x] Loading, empty, and error states

## 3. Smallest end-to-end AI path

- [x] Shared Gemini client (server-side only, credential validation)
- [x] Six structured-output agents with Pydantic schemas (CEO, Market, Product, Architecture, Marketing, Finance)
- [x] Sequential LangGraph graph with CEO node
- [x] `POST /projects/{id}/run` starts real execution (no mocked success; verifies missing API key halts cleanly)
- [x] Frontend shows live/polled agent status and retry actions
- [x] Persist run + CEO output to SQLite

## 4. Remaining agents + orchestrator

- [x] Market Research agent (structured SWOT, audience, competitors; no fabricated sources)
- [x] Product Designer agent
- [x] Software Architect agent
- [x] Marketing agent
- [x] Financial Planning agent
- [x] Orchestrator: shared context, validation, failure handling, timeouts
- [x] Sequential default; parallel only where dependencies allow
- [x] Consolidated blueprint schema and merge step

## 5. Results UI + charts

- [x] Per-agent result panels (6 specialist tabs implemented on `/projects/[id]`)
- [x] Consolidated blueprint view (business, market, product, architecture, marketing, finance)
- [ ] Recharts for budget/revenue/cost where data exists
- [ ] Claim provenance labels (AI-generated, assumption, estimate)

## 6. Reports, PDF, history

- [x] Backend report assembly (ReportLab PDF generator implemented in `app/reports/pdf_generator.py`)
- [x] PDF export endpoint (`GET /projects/{id}/export` returning `application/pdf`)
- [x] Project history list and reopen (Dashboard lists all SQLite projects with links)
- [x] Frontend download of PDF (Connected Export Blueprint PDF button in `ProjectDetailClient.tsx`)

## 7. Hardening and docs

- [x] Input validation and API timeouts
- [x] Agent failure surfaces in backend and status API (sanitized errors, credential redaction)
- [x] Essential tests for schemas, orchestration order, API, PDF (73 automated tests passing, including status regression tests)
- [x] Application-wide status consistency verified across SQLite records and frontend UI
- [x] README setup, run, test, and architecture sections complete
- [x] Responsive check (desktop + mobile layouts)

## Definition of done (do not mark features done early)

- Real Gemini calls, not hardcoded agent payloads
- Secrets never in frontend
- Failures handled, not simulated as success
- Tests covering the changed path have been run
