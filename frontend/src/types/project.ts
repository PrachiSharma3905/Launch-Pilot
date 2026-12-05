export type PredefinedIndustryType =
  | "B2B SaaS"
  | "FinTech"
  | "HealthTech"
  | "AI & Developer Tools"
  | "E-Commerce & Retail"
  | "EdTech"
  | "Climate & CleanTech"
  | "Logistics & Supply Chain"
  | "Other";

export type IndustryType = PredefinedIndustryType | (string & {});

export type PlatformType =
  | "Web Application (SaaS)"
  | "Mobile App (iOS & Android)"
  | "Cross-Platform"
  | "API & Headless Service"
  | "Browser Extension"
  | "Desktop Software";

export type BudgetType = number | string;

export type AgentTabId =
  | "ceo"
  | "market"
  | "product"
  | "architecture"
  | "marketing"
  | "finance";

export interface CeoBlueprint {
  executiveSummary: string;
  problemStatement: string;
  solutionOverview: string;
  valueProposition: string[];
  strategicObjectives: { quarter: string; goal: string; kpi: string }[];
  riskMitigationMatrix: { risk: string; severity: "Low" | "Medium" | "High"; mitigation: string }[];
}

export interface MarketResearchBlueprint {
  marketSize: {
    tam: string;
    sam: string;
    som: string;
    description: string;
  };
  customerPersonas: {
    name: string;
    role: string;
    painPoints: string[];
    buyingMotivation: string;
  }[];
  competitors: {
    name: string;
    type: "Direct" | "Indirect";
    strengths: string;
    weaknesses: string;
    ourDifferentiator: string;
  }[];
  marketTailwinds: string[];
}

export interface ProductDesignerBlueprint {
  corePhilosophy: string;
  mvpFeatures: { feature: string; description: string; priority: "Must Have" | "Should Have" | "Nice to Have" }[];
  v2Roadmap: string[];
  userJourney: { step: number; title: string; userAction: string; systemResponse: string }[];
  designPrinciples: string[];
}

export interface SoftwareArchitectBlueprint {
  techStack: {
    category: string;
    recommendation: string;
    rationale: string;
  }[];
  architectureSummary: string;
  coreServices: { service: string; purpose: string; protocol: string }[];
  databaseSchemaPreview: {
    table: string;
    keyFields: string[];
  }[];
  securityAndScalability: string[];
}

export interface MarketingBlueprint {
  positioningStatement: string;
  goBorderStrategy: string;
  acquisitionChannels: {
    channel: string;
    strategy: string;
    expectedCac: string;
    timeframe: string;
  }[];
  launchMilestones: { week: string; activity: string; deliverable: string }[];
  contentGrowthLoops: string[];
}

export interface FinanceBlueprint {
  monetizationModel: string;
  pricingTiers: {
    tier: string;
    price: string;
    features: string[];
    targetAudience: string;
  }[];
  unitEconomics: {
    metric: string;
    projectedValue: string;
    context: string;
  }[];
  monthlyProjections: {
    month: string;
    users: number;
    mrr: string;
    burnRate: string;
  }[];
  runwayAndBreakeven: {
    estimatedRunway: string;
    breakevenHorizon: string;
    capitalRequirement: string;
  };
}

export interface ProjectBlueprint {
  ceo: CeoBlueprint;
  market: MarketResearchBlueprint;
  product: ProductDesignerBlueprint;
  architecture: SoftwareArchitectBlueprint;
  marketing: MarketingBlueprint;
  finance: FinanceBlueprint;
}

export interface Project {
  id: string;
  title: string;
  idea: string;
  industry: IndustryType;
  targetAudience: string;
  budget: number | string;
  budgetAmount?: number | null;
  budget_amount?: number | null;
  budgetCurrency?: string;
  budget_currency?: string;
  platform: PlatformType;
  createdAt: string;
  status: string;
  execution_status?: string;
  isDemo?: boolean;
  is_demo?: boolean;
  userId?: string | null;
  user_id?: string | null;
  blueprint: ProjectBlueprint;
}

export interface ProjectFormData {
  title: string;
  idea: string;
  industry: IndustryType;
  targetAudience: string;
  budget: number;
  budget_currency: string;
  platform: PlatformType;
}
