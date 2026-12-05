"use client";

import { Project, ProjectFormData, ProjectBlueprint } from "@/types/project";
import { INITIAL_MOCK_PROJECTS } from "@/data/mockProjects";
import { formatBudgetDisplay } from "@/lib/budget";

const STORAGE_KEY = "launchpilot_projects_v1";

/**
 * Returns all projects stored in localStorage, or seeds with INITIAL_MOCK_PROJECTS
 */
export function getStoredProjects(): Project[] {
  if (typeof window === "undefined") {
    return INITIAL_MOCK_PROJECTS;
  }

  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(INITIAL_MOCK_PROJECTS));
      return INITIAL_MOCK_PROJECTS;
    }
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed) && parsed.length > 0) {
      return parsed;
    }
    return INITIAL_MOCK_PROJECTS;
  } catch (err) {
    console.error("Failed to read projects from storage, using defaults", err);
    return INITIAL_MOCK_PROJECTS;
  }
}

/**
 * Finds a project by ID
 */
export function getProjectById(id: string): Project | undefined {
  const projects = getStoredProjects();
  return projects.find((p) => p.id === id);
}

/**
 * Generates a realistic blueprint based on user input for newly created projects
 * Clearly flags that full AI generation will happen via LangGraph in backend phase.
 */
function createGeneratedBlueprint(formData: ProjectFormData): ProjectBlueprint {
  const formattedBudget = formatBudgetDisplay(
    formData.budget,
    undefined,
    formData.budget_currency
  );
  return {
    ceo: {
      executiveSummary: `${formData.title} aims to disrupt the ${formData.industry} landscape by delivering a targeted solution built for ${formData.targetAudience}. Designed for deployment as a ${formData.platform}, this initiative solves critical workflow bottlenecks while optimizing operational overhead under a ${formattedBudget} budget.`,
      problemStatement: `Current ${formData.industry} operators and their target end-users (${formData.targetAudience}) lack dedicated, intelligent automation, leading to wasted billable hours, fractured communication, and excessive customer churn.`,
      solutionOverview: `An end-to-end intelligent platform executing "${formData.idea}". Features modular workflows, turnkey setup, and high-visibility analytics.`,
      valueProposition: [
        `Directly addresses core pain points for ${formData.targetAudience}`,
        `Optimized for ${formData.platform} with low latency and intuitive UX`,
        `Capital efficient: tailored to launch within ${formattedBudget}`,
        `Automated reporting and clear ROI realization within 30 days`,
      ],
      strategicObjectives: [
        {
          quarter: "Phase 1 (MVP)",
          goal: "Launch closed beta with 10 founding customer accounts",
          kpi: "80%+ weekly active retention and initial user feedback cycles",
        },
        {
          quarter: "Phase 2 (Growth)",
          goal: "Expand to self-serve onboarding and introduce paid subscription tier",
          kpi: "Reach $10k monthly recurring revenue with < 2% churn",
        },
        {
          quarter: "Phase 3 (Scale)",
          goal: "Integrate workflow automation ecosystem and enterprise SSO",
          kpi: "Scale to 250+ paying organizations",
        },
      ],
      riskMitigationMatrix: [
        {
          risk: "Initial customer adoption friction and inertia",
          severity: "Medium",
          mitigation: "Offer a seamless 14-day zero-friction onboarding flow and concierge setup support.",
        },
        {
          risk: "Competitive pressure from incumbents in " + formData.industry,
          severity: "Medium",
          mitigation: "Focus strictly on vertical-specific workflows and hyper-responsive user experience.",
        },
        {
          risk: "Budget constraints during early engineering",
          severity: "Low",
          mitigation: "Leverage serverless architectures and modular AI agent pipelines to minimize cloud burn.",
        },
      ],
    },
    market: {
      marketSize: {
        tam: "$14.8 Billion",
        sam: "$2.9 Billion",
        som: "$180 Million",
        description: `High-velocity market segment within ${formData.industry}, driven by digital transformation and specialized demand from ${formData.targetAudience}.`,
      },
      customerPersonas: [
        {
          name: "Primary Champion",
          role: `Key Decision Maker in ${formData.industry}`,
          painPoints: [
            "Overloaded by manual administrative processes and fragmented spreadsheets",
            "Lack of visibility into real-time operational efficiency metrics",
            "Urgent need for modern tools that integrate with existing workflows",
          ],
          buyingMotivation: "Needs an intuitive software solution that proves ROI in the first billing cycle.",
        },
      ],
      competitors: [
        {
          name: "Traditional Incumbent Solutions",
          type: "Direct",
          strengths: "Established brand presence and legacy customer base",
          weaknesses: "Clunky UI, outdated technology stack, and high multi-thousand dollar setup fees",
          ourDifferentiator: `Modern, streamlined ${formData.platform} built specifically for modern operators.`,
        },
        {
          name: "Manual Spreadsheets & Generic Tools",
          type: "Indirect",
          strengths: "Low immediate monetary cost",
          weaknesses: "Severe operational bottleneck, lack of audit trails, zero predictive intelligence",
          ourDifferentiator: "Automated end-to-end workflows that save hours each week.",
        },
      ],
      marketTailwinds: [
        "Accelerating demand for automated vertical SaaS tools",
        "Decreasing barrier to software adoption among mid-market and SMB operators",
        "Advancements in AI enabling automated reasoning and personalized recommendations",
      ],
    },
    product: {
      corePhilosophy: "Simplicity first. The core workflow must be executable in under 3 clicks with zero manual setup headache.",
      mvpFeatures: [
        {
          feature: "Core Workflow Automation Engine",
          description: `Primary execution pipeline for ${formData.idea}`,
          priority: "Must Have",
        },
        {
          feature: "Interactive Analytics & KPI Dashboard",
          description: "Real-time metrics, status breakdowns, and historical performance tracking",
          priority: "Must Have",
        },
        {
          feature: "Role-Based Team Access & Permissions",
          description: "Granular access controls for admins, team members, and external collaborators",
          priority: "Should Have",
        },
        {
          feature: "Automated Data Export & Integration Webhooks",
          description: "One-click export to CSV/PDF and outbound webhook triggers for external notifications",
          priority: "Must Have",
        },
      ],
      v2Roadmap: [
        "Custom workflow automation builder with conditional triggers",
        "Native integrations with top industry CRM and accounting systems",
        "Advanced predictive analytics powered by autonomous AI agent loops",
      ],
      userJourney: [
        {
          step: 1,
          title: "Account Setup & Workspace Configuration",
          userAction: "User enters company details and selects target preference",
          systemResponse: "Workspace provisioned with industry defaults in under 30 seconds",
        },
        {
          step: 2,
          title: "Execute Primary Workflow",
          userAction: "Submits initial dataset or launches primary task",
          systemResponse: "Real-time processing with immediate visual confirmation and suggestions",
        },
        {
          step: 3,
          title: "Review Insights & Take Action",
          userAction: "Inspects generated output and shares with team",
          systemResponse: "Auto-generates summary dashboard and archives activity log",
        },
      ],
      designPrinciples: [
        "Frictionless User Experience: Clear navigation hierarchy with zero clutter",
        "Responsive Everywhere: Seamless experience across desktop monitors and mobile devices",
        "Consistent Visual Feedback: Status badges, clear confirmation toasts, and informative states",
      ],
    },
    architecture: {
      techStack: [
        {
          category: "Frontend Application",
          recommendation: "Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS",
          rationale: "High performance rendering, modern component architecture, and responsive SaaS styling.",
        },
        {
          category: "Backend API Layer",
          recommendation: "FastAPI, Python 3.12, Pydantic v2",
          rationale: "Fast async request processing with auto-generated OpenAPI documentation and typed validation.",
        },
        {
          category: "AI Agent Orchestration",
          recommendation: "LangGraph + Google Gemini 2.0 Flash",
          rationale: "Multi-agent cyclic orchestration with shared state validation and fast reasoning.",
        },
        {
          category: "Database & Storage",
          recommendation: "PostgreSQL with SQLAlchemy 2.0 (SQLite for local development)",
          rationale: "Reliable relational data modeling, transactional guarantees, and fast query execution.",
        },
      ],
      architectureSummary: `Modern full-stack web architecture with a decoupled Next.js frontend communicating with a FastAPI asynchronous backend. LangGraph coordinates specialized agents with shared context validation.`,
      coreServices: [
        { service: "Web Interface Service", purpose: "Delivers responsive UI and dashboard components", protocol: "HTTPS / Next.js" },
        { service: "API & Authentication Service", purpose: "Validates incoming user requests and handles project state", protocol: "REST / FastAPI" },
        { service: "Multi-Agent Orchestrator", purpose: "Executes specialist agents with structured Pydantic outputs", protocol: "LangGraph" },
      ],
      databaseSchemaPreview: [
        { table: "projects", keyFields: ["id (UUID)", "title", "idea", "industry", "created_at", "status"] },
        { table: "agent_outputs", keyFields: ["id", "project_id (FK)", "agent_type", "output_json", "completed_at"] },
      ],
      securityAndScalability: [
        "Stateless JWT authentication with secure HTTP-only session cookies",
        "Strict CORS origin policy limiting browser access to trusted frontend host",
        "Rate limiting and input sanitization to prevent denial of service and injection risks",
      ],
    },
    marketing: {
      positioningStatement: `For ${formData.targetAudience} needing a reliable way to solve key operational challenges in ${formData.industry}, ${formData.title} is the modern ${formData.platform} that delivers clarity, speed, and proven ROI.`,
      goBorderStrategy: `Focused digital launch targeting niche professional communities, direct outreach to early champions in ${formData.industry}, and product-led freemium trials.`,
      acquisitionChannels: [
        {
          channel: `Niche ${formData.industry} Forums & Professional Networks`,
          strategy: "Publishing detailed case studies and workflow breakdown playbooks",
          expectedCac: "$85",
          timeframe: "Month 1 - 3",
        },
        {
          channel: "Search Engine Optimization & Long-Tail Content",
          strategy: "Targeting high-intent query terms around workflow pain points",
          expectedCac: "$40",
          timeframe: "Month 3 - 6",
        },
        {
          channel: "Direct Referral & Collaborative Loops",
          strategy: "Incentivize existing users with extra feature allowances for invitations",
          expectedCac: "$25",
          timeframe: "Ongoing",
        },
      ],
      launchMilestones: [
        { week: "Week 1", activity: "Release landing page with interactive product preview", deliverable: "Collect 100+ beta waitlist signups" },
        { week: "Week 2-4", activity: "Deploy MVP to initial 10 pilot testers", deliverable: "Achieve 90%+ task completion rate" },
        { week: "Week 5-8", activity: "Public launch on Product Hunt and industry directories", deliverable: "Drive 1,000+ targeted organic visitors" },
      ],
      contentGrowthLoops: [
        "Shareable accomplishment summaries: Users can generate visual reports to demonstrate saved hours to team members",
        "Free lightweight evaluation tools that demonstrate immediate value before signup",
      ],
    },
    finance: {
      monetizationModel: "Tiered SaaS subscription with a self-serve trial and enterprise custom tiers.",
      pricingTiers: [
        {
          tier: "Starter Tier",
          price: "$29 / month",
          features: ["Core workflow access", "Single user license", "Weekly summary reports", "Standard community support"],
          targetAudience: `Solo operators and small teams in ${formData.industry}`,
        },
        {
          tier: "Professional (Recommended)",
          price: "$79 / month",
          features: ["Full feature suite", "Up to 5 team seats", "Real-time analytics & priority support", "Custom integrations"],
          targetAudience: "Growing organizations with active daily workflows",
        },
        {
          tier: "Enterprise Tier",
          price: "$199+ / month",
          features: ["Unlimited seats", "Dedicated account onboarding", "Custom SLA & SOC2 audit exports", "API webhook access"],
          targetAudience: "Established companies requiring customized deployment",
        },
      ],
      unitEconomics: [
        { metric: "Gross Margin", projectedValue: "84%", context: "Low server compute and serverless operational overhead" },
        { metric: "Average Revenue Per User (ARPU)", projectedValue: "$68 / mo", context: "Blended mix of Starter and Pro customers" },
        { metric: "Target Payback Period", projectedValue: "2.4 Months", context: "Rapid CAC recovery via organic community acquisition" },
      ],
      monthlyProjections: [
        { month: "Month 1", users: 10, mrr: "$680", burnRate: "$2,000" },
        { month: "Month 3", users: 45, mrr: "$3,060", burnRate: "$3,500" },
        { month: "Month 6", users: 140, mrr: "$9,520", burnRate: "$5,000" },
        { month: "Month 12", users: 480, mrr: "$32,640", burnRate: "$10,000" },
      ],
      runwayAndBreakeven: {
        estimatedRunway: "Capital-efficient launch designed within " + formattedBudget,
        breakevenHorizon: "Month 5 - 6 (Projected cash flow positive upon reaching ~75 paid accounts)",
        capitalRequirement: "Low initial deployment expenditure, re-investing early subscription revenue into product roadmap",
      },
    },
  };
}

/**
 * Creates and stores a new project
 */
export function createNewProject(formData: ProjectFormData): Project {
  const newProject: Project = {
    id: `proj-${Date.now().toString(36)}-${Math.random().toString(36).substring(2, 6)}`,
    title: formData.title.trim() || "Untitled Venture",
    idea: formData.idea.trim(),
    industry: formData.industry,
    targetAudience: formData.targetAudience.trim() || "Target Market Customers",
    budget: formData.budget,
    budgetCurrency: formData.budget_currency || "USD",
    budget_currency: formData.budget_currency || "USD",
    platform: formData.platform,
    createdAt: new Date().toISOString().split("T")[0],
    status: "Ready",
    isDemo: false,
    blueprint: createGeneratedBlueprint(formData),
  };

  const existing = getStoredProjects();
  const updated = [newProject, ...existing];

  if (typeof window !== "undefined") {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
    } catch (err) {
      console.error("Failed to write to localStorage", err);
    }
  }

  return newProject;
}

/**
 * Deletes a project by ID
 */
export function deleteProject(id: string): Project[] {
  const existing = getStoredProjects();
  const filtered = existing.filter((p) => p.id !== id);
  if (typeof window !== "undefined") {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(filtered));
    } catch (err) {
      console.error("Failed to update localStorage", err);
    }
  }
  return filtered;
}
