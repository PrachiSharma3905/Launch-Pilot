# LaunchPilot AI 🚀

**Turn your startup idea into a structured business blueprint with AI.**

LaunchPilot is a multi-agent AI platform designed to help aspiring entrepreneurs transform a simple business idea into a comprehensive startup plan. By combining specialized AI agents with an orchestration system, the platform generates insights across business strategy, market research, product development, software architecture, marketing, and financial planning.

---

## Overview

Building a startup involves making decisions across multiple areas, from understanding the market to designing a product and planning finances. LaunchPilot brings these areas together in one platform.

Users can describe their startup idea in natural language, and LaunchPilot coordinates six specialized AI agents to generate a structured startup blueprint.

### Six Specialized AI Agents

| Agent                    | Responsibilities                                                                           |
| ------------------------ | ------------------------------------------------------------------------------------------ |
| CEO Agent                | Executive summary, business strategy, value proposition, objectives, and risk analysis     |
| Market Research Agent    | Market sizing (TAM, SAM, SOM), customer personas, competitor analysis, and industry trends |
| Product Designer Agent   | Product vision, MVP features, user journeys, and product roadmap                           |
| Software Architect Agent | Technology recommendations, system architecture, database design, and security             |
| Marketing Agent          | Brand positioning, go-to-market strategy, marketing channels, and launch planning          |
| Financial Planning Agent | Revenue models, pricing strategies, unit economics, financial projections, and runway      |

An AI orchestrator coordinates the agents and combines their outputs into a unified startup blueprint.

---

## Key Features

- **AI-Powered Startup Planning:** Convert natural-language ideas into structured startup plans.
- **Multi-Agent Architecture:** Six specialized agents work together through a LangGraph-based orchestration workflow.
- **Project Management:** Create, view, manage, and organize startup projects.
- **Authentication:** Secure user registration, login, and project ownership.
- **Market Analysis:** Generate market sizing, customer personas, and competitor insights.
- **Product Planning:** Explore MVP features, product roadmaps, and user journeys.
- **Technical Planning:** Get architecture recommendations and technology stack suggestions.
- **Financial Planning:** Generate pricing strategies, revenue models, and financial projections.
- **Multi-Currency Support:** Work with financial estimates in different currencies.
- **PDF Export:** Export generated startup blueprints as PDF reports.
- **Responsive Interface:** Access the platform through a modern web interface.

---

## Technology Stack

| Layer             | Technologies                  |
| ----------------- | ----------------------------- |
| Frontend          | Next.js 16, React, TypeScript |
| Styling           | Tailwind CSS, Lucide Icons    |
| Backend           | Python, FastAPI               |
| Data Validation   | Pydantic                      |
| Database          | SQLite, SQLAlchemy            |
| AI Orchestration  | LangGraph                     |
| Language Model    | Google Gemini API             |
| Authentication    | JWT, bcrypt                   |
| Report Generation | PDF Export                    |

---

## Application Architecture

LaunchPilot follows a frontend-backend architecture with an AI orchestration layer.

```text
                 USER
                   |
                   v
          NEXT.JS FRONTEND
                   |
                   v
             FASTAPI BACKEND
                   |
          +--------+--------+
          |                 |
          v                 v
     AUTHENTICATION      DATABASE
          |                 |
          +--------+--------+
                   |
                   v
           LANGGRAPH ORCHESTRATOR
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
      CEO        MARKET      PRODUCT
      AGENT      RESEARCH    DESIGNER
                 AGENT       AGENT
       |           |           |
       +-----------+-----------+
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
   SOFTWARE     MARKETING   FINANCIAL
   ARCHITECT    AGENT       PLANNING
   AGENT                    AGENT
       |           |           |
       +-----------+-----------+
                   |
                   v
          STARTUP BLUEPRINT
                   |
                   v
             PDF EXPORT
```

The Gemini API key is stored on the backend and is never exposed to the browser.

---

## Project Structure

```text
LaunchPilot/
│
├── frontend/
│   ├── src/
│   │   ├── app/              # Application pages and routes
│   │   ├── components/       # Reusable UI components
│   │   ├── lib/              # API clients and utilities
│   │   └── types/            # TypeScript definitions
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/              # API endpoints
│   │   ├── agents/           # Six specialist AI agents
│   │   ├── core/             # Configuration and shared logic
│   │   ├── db/               # Database configuration
│   │   ├── models/           # SQLAlchemy models
│   │   ├── orchestration/    # LangGraph workflow
│   │   ├── prompts/          # Agent prompts
│   │   ├── reports/          # Blueprint and PDF generation
│   │   ├── schemas/          # Pydantic schemas
│   │   └── services/         # AI and application services
│   ├── tests/                # Backend test suite
│   └── requirements.txt
│
└── README.md
```

---

## Getting Started

Follow these steps to run LaunchPilot locally.

### Prerequisites

Make sure the following are installed:

- Node.js 20 or later
- Python 3.11 or later
- Git
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/PrachiSharma3905/Launch-Pilot.git
cd Launch-Pilot
```

### 2. Set Up the Backend

Open a terminal and navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Configure your environment variables using the backend environment example file. Add your Gemini API key and other required configuration values.

Start the backend:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

The backend will be available at:

- API: [http://localhost:8000](http://localhost:8000)
- API documentation: [http://localhost:8000/docs](http://localhost:8000/docs)

### 3. Set Up the Frontend

Open a second terminal:

```bash
cd frontend
npm install
```

Configure the frontend environment variables using the provided example file.

Start the development server:

```bash
npm run dev
```

Open the application:

[**http://localhost:3000**](http://localhost:3000)

---

## API Overview

The FastAPI backend provides endpoints for authentication, project management, and application health.

| Method | Endpoint         | Description                               |
| ------ | ---------------- | ----------------------------------------- |
| GET    | `/health`        | Check backend availability                |
| POST   | `/auth/register` | Register a new user                       |
| POST   | `/auth/login`    | Authenticate a user                       |
| GET    | `/auth/me`       | Retrieve the authenticated user's details |
| POST   | `/auth/logout`   | Log out                                   |
| POST   | `/projects`      | Create a startup project                  |
| GET    | `/projects`      | Retrieve projects                         |
| GET    | `/projects/{id}` | Retrieve a specific project               |
| DELETE | `/projects/{id}` | Delete a project                          |

Interactive API documentation is available through Swagger UI at `/docs`.

---

## Testing

### Backend Tests

From the backend directory:

```bash
python -m pytest
```

### Frontend Build

From the frontend directory:

```bash
npm run build
```

---

## Security

LaunchPilot incorporates several security practices:

- JWT-based authentication.
- Password hashing using bcrypt.
- User-specific project access and ownership checks.
- Protected application routes.
- Server-side handling of Gemini API credentials.
- Environment variables for sensitive configuration.
- Input validation using Pydantic.

AI-generated outputs should be treated as planning suggestions and independently verified before making business or financial decisions.

---

## Project Status

LaunchPilot is an actively developed academic project. Its core platform includes the frontend, backend, authentication, project management, and multi-agent startup planning workflow.

Further improvements will focus on agent output quality, workflow optimization, and additional startup planning capabilities.

-
---

**LaunchPilot AI — From an idea to a startup blueprint.**
