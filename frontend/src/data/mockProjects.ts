import { Project } from "@/types/project";

export const INITIAL_MOCK_PROJECTS: Project[] = [
  {
    id: "proj-fleetai-991",
    title: "EcoFleet Intelligence",
    idea: "An AI-powered fleet routing and telemetry copilot that helps electric and hybrid commercial vans cut charging idle times and battery degradation by 34%.",
    industry: "Climate & CleanTech",
    targetAudience: "Mid-sized urban delivery logistics managers & fleet owners (10-150 vehicles)",
    budget: "$50,000 - $250,000 (Seed Funded)",
    platform: "Web Application (SaaS)",
    createdAt: "2026-10-10",
    status: "Ready",
    isDemo: true,
    blueprint: {
      ceo: {
        executiveSummary:
          "EcoFleet Intelligence transforms commercial electric vehicle operations from reactive charging nightmares into predictive, profit-maximizing logistics. By bridging vehicle CAN-bus telemetry, real-time grid spot pricing, and dynamic dispatch routes, EcoFleet empowers commercial operators to cut energy expenditures by 28% and extend battery lifespan by 2.4 years.",
        problemStatement:
          "Urban delivery fleets electrifying under municipal clean-air mandates face severe operational friction: sudden peak-hour charging rate spikes, unexpected midday battery depletion leading to delayed deliveries, and rapid battery capacity degradation due to unmanaged thermal and fast-charge cycles.",
        solutionOverview:
          "An autonomous fleet energy telemetry copilot that ingest real-time battery state-of-health, weather forecasts, route elevation, and electricity tariff data to orchestrate optimal depot charging windows and mid-route top-ups without missing delivery SLAs.",
        valueProposition: [
          "28% reduction in fleet kWh charging expenses through automated off-peak energy scheduling",
          "Elimination of mid-day battery stranding events via predictive range modeling",
          "Extend battery replacement warranty cycles by up to 30%",
          "Turnkey telematics integration with Geotab, Samsara, and standard OBD-II dongles in under 15 minutes",
        ],
        strategicObjectives: [
          {
            quarter: "Q1 2027",
            goal: "Pilot with 5 regional delivery operators covering 250 active commercial vans",
            kpi: "Zero delivery SLA breaches due to low state-of-charge; 94% telemetry uptime",
          },
          {
            quarter: "Q2 2027",
            goal: "Integrate automated utility demand-response rebate API for grid payouts",
            kpi: "$1,200 annual ancillary revenue generated per connected commercial vehicle",
          },
          {
            quarter: "Q3 2027",
            goal: "Achieve SOC-2 Type II certification and launch multi-depot automated load balancing",
            kpi: "Expansion to 1,500 contracted vehicles; < 1.5% monthly enterprise logo churn",
          },
        ],
        riskMitigationMatrix: [
          {
            risk: "Fleet telematics API fragmentation across older OEM hardware",
            severity: "High",
            mitigation:
              "Develop hardware-agnostic ingestion pipelines using open telematics standards (GB/T & ISO 15118) plus certified adapter SDKs for Samsara and Geotab.",
          },
          {
            risk: "Grid tariff complexity and fluctuating spot price models",
            severity: "Medium",
            mitigation:
              "Partner with utility data aggregators (Arcadia / EnergyHub) to maintain live day-ahead pricing APIs across top 40 metropolitan regions.",
          },
          {
            risk: "Driver reluctance to follow dynamic charging recommendations",
            severity: "Medium",
            mitigation:
              "Gamified driver mobile companion app with zero-friction navigation turn-by-turn prompts and eco-driving incentive credits.",
          },
        ],
      },
      market: {
        marketSize: {
          tam: "$28.4 Billion",
          sam: "$6.2 Billion",
          som: "$480 Million",
          description:
            "The global commercial EV telematics and fleet electrification management market is expanding at 26.8% CAGR, fueled by European and US state zero-emission delivery mandates.",
        },
        customerPersonas: [
          {
            name: "Marcus Vance",
            role: "VP of Fleet Operations, Regional Metro Logistics",
            painPoints: [
              "Blindsided by $18,000 monthly demand charges when vans plug in simultaneously at 5 PM",
              "Drivers constantly anxious about winter range drops impacting afternoon delivery drops",
              "Lack of a single dashboard unifying EV charger hardware with GPS fleet tracking",
            ],
            buyingMotivation:
              "Must achieve company carbon-neutral targets while proving lower total cost of ownership (TCO) compared to diesel fleets.",
          },
          {
            name: "Elena Rostova",
            role: "Depot Facility & Sustainability Lead",
            painPoints: [
              "Grid transformer capacity at depot cannot support all 40 Level-2 chargers firing at once without trips",
              "Spreadsheet-based charging schedules fall apart whenever a shift runs late",
            ],
            buyingMotivation:
              "Needs automated load sharing without investing $300k+ in utility substation upgrades.",
          },
        ],
        competitors: [
          {
            name: "Samsara EV Module",
            type: "Direct",
            strengths: "Broad brand recognition, mature hardware supply chain, existing enterprise relationships",
            weaknesses: "Generic telematics; lacks deep battery thermal degradation algorithms and dynamic energy tariff optimization",
            ourDifferentiator: "Proprietary battery chemistry lifetime preservation algorithms and utility demand-response cash back arbitrage",
          },
          {
            name: "Flipturn / Ampcontrol",
            type: "Direct",
            strengths: "Strong depot charger hardware control protocols (OCPP)",
            weaknesses: "Focused purely on static depot chargers, blind to mid-route dynamic telemetry and payload weight variations",
            ourDifferentiator: "Holistic telematics + routing + depot optimization in a unified single-pane interface",
          },
          {
            name: "Manual Spreadsheets & OEM Apps",
            type: "Indirect",
            strengths: "Zero incremental software cost",
            weaknesses: "Error-prone, unscalable, zero automated load balancing or peak-shaving",
            ourDifferentiator: "Automated real-time orchestration that pays for itself in the first 45 days of deployment",
          },
        ],
        marketTailwinds: [
          "California Advanced Clean Fleets mandate requiring 100% zero-emission purchase targets",
          "EU Corporate Sustainability Due Diligence Directive forcing tier-1 logistics audit trails",
          "Rapid adoption of ISO 15118 (Plug & Charge) enabling secure automated vehicle-to-cloud handshakes",
        ],
      },
      product: {
        corePhilosophy:
          "Zero cognitive load for drivers; mathematical certainty for depot managers. Every recommendation must directly preserve battery equity or lower utility dollars.",
        mvpFeatures: [
          {
            feature: "Depot Smart Charge Scheduler",
            description:
              "Auto-sequences overnight vehicle plug-in queues to avoid peak utility demand surges while guaranteeing 100% departure readiness.",
            priority: "Must Have",
          },
          {
            feature: "Dynamic Range Predictor",
            description:
              "Calculates real-world range factoring payload weight, cabin HVAC usage, terrain gradient, and ambient temperature.",
            priority: "Must Have",
          },
          {
            feature: "Fleet Health & Battery Degradation Telemetry",
            description:
              "Continuous State of Health (SoH) tracking flagging premature cell imbalances before catastrophic road failure.",
            priority: "Must Have",
          },
          {
            feature: "Utility Arbitrage & Automated Rebates",
            description:
              "Direct connection with utility demand-response programs to curtail load during grid strain events for cash rewards.",
            priority: "Should Have",
          },
          {
            feature: "Turnkey Telematics Webhook Ingestion",
            description: "One-click connection for Geotab, Samsara, and Motive telematics feeds.",
            priority: "Must Have",
          },
          {
            feature: "Driver Mobile Companion (iOS/PWA)",
            description:
              "Provides simple green/yellow route guidance and automated charging stop directions.",
            priority: "Should Have",
          },
        ],
        v2Roadmap: [
          "Vehicle-to-Grid (V2G) bidirectional power dispatch during depot idle hours",
          "Predictive parts maintenance for regenerative brake pads and cooling pumps",
          "Autonomous fleet-wide carbon offset credit generation and trading registry",
        ],
        userJourney: [
          {
            step: 1,
            title: "Fleet Telematics Connect",
            userAction: "Manager authorizes Geotab or Samsara API key in Settings",
            systemResponse: "EcoFleet auto-discovers 38 electric delivery vans and imports 30-day historical drive cycles.",
          },
          {
            step: 2,
            title: "Utility Tariff Setup",
            userAction: "Enters depot address and selects utility provider rate schedule",
            systemResponse: "System builds 24-hour tariff heatmap showing peak ($0.42/kWh) and super-off-peak ($0.09/kWh) windows.",
          },
          {
            step: 3,
            title: "Autonomous Dispatch & Overnight Sync",
            userAction: "Drivers plug in vehicles at end-of-shift (6:00 PM)",
            systemResponse:
              "EcoFleet staggers charging start times, avoiding $3,500 demand charge penalty while reaching 100% charge by 6:00 AM.",
          },
        ],
        designPrinciples: [
          "Information Hierarchy: Urgent fleet anomalies (low battery risk, unplugged vehicle) always surface above informational graphs",
          "Sub-second Map Performance: Real-time map with clustered vehicle markers and live SOC rings",
          "High Contrast Dark & Light Modes: Tailored for dimly-lit depot operations offices as well as sunlight field tablets",
        ],
      },
      architecture: {
        techStack: [
          {
            category: "Frontend UI",
            recommendation: "Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS, Lucide",
            rationale: "High performance server-rendered dashboards with fast interactive client components and responsive layouts.",
          },
          {
            category: "Backend Engine",
            recommendation: "FastAPI, Python 3.12, Pydantic v2, AnyIO",
            rationale: "High throughput async I/O ideal for thousands of concurrent streaming vehicle telemetry pings.",
          },
          {
            category: "Agent Orchestration",
            recommendation: "LangGraph + Google Gemini 2.0 Flash",
            rationale: "Deterministic state graphs with sub-second structured JSON reasoning for complex dispatch plans.",
          },
          {
            category: "Database & Time-Series",
            recommendation: "PostgreSQL 16 with TimescaleDB extension + SQLite (local development)",
            rationale: "Optimized for high-frequency GPS coordinate and battery state telemetry queries.",
          },
          {
            category: "Caching & Message Queue",
            recommendation: "Redis 7 & Celery / BullMQ",
            rationale: "Low-latency vehicle state caching and asynchronous schedule calculation jobs.",
          },
        ],
        architectureSummary:
          "Event-driven microservices architecture where vehicle telematics gateways stream telemetry every 15-30 seconds into Redis pub/sub. A charging optimization engine re-computes depot power allocation every 5 minutes and pushes schedules via OCPP 2.0.1 to chargers.",
        coreServices: [
          {
            service: "Telemetry Gateway Service",
            purpose: "Validates and ingests vehicle CAN-bus packets and GPS feeds",
            protocol: "MQTT / WebSockets / HTTPS",
          },
          {
            service: "Energy Optimization Planner",
            purpose: "Runs linear programming solver for depot electrical load vs tariff pricing",
            protocol: "gRPC internal / REST",
          },
          {
            service: "OCPP Smart Charging Bridge",
            purpose: "Dispatches dynamic amperage limits (16A to 48A) to physical EVSE stations",
            protocol: "OCPP 2.0.1 JSON over WebSockets",
          },
          {
            service: "Reporting & Export Engine",
            purpose: "Compiles regulatory compliance reports and carbon offset verification PDFs",
            protocol: "Async Task Worker",
          },
        ],
        databaseSchemaPreview: [
          {
            table: "vehicles",
            keyFields: ["id (UUID)", "vin (VARCHAR)", "make_model", "battery_capacity_kwh", "current_soh_pct", "status"],
          },
          {
            table: "telemetry_snapshots",
            keyFields: ["id", "vehicle_id (FK)", "recorded_at (TIMESTAMP)", "soc_pct", "battery_temp_c", "lat", "lng", "speed_kmh"],
          },
          {
            table: "charging_schedules",
            keyFields: ["id", "depot_id", "vehicle_id (FK)", "scheduled_start", "scheduled_end", "target_soc_pct", "allocated_kw"],
          },
          {
            table: "utility_tariffs",
            keyFields: ["id", "provider_name", "rate_name", "tier_rules_json", "demand_charge_per_kw"],
          },
        ],
        securityAndScalability: [
          "Role-Based Access Control (RBAC): SuperAdmin, Depot Manager, Field Technician, Read-Only Auditor",
          "mTLS and API token signing for all external telematics webhooks and OCPP charger links",
          "Automated time-series data retention tiering (raw points kept 90 days, 1-hour rollups kept 3 years)",
        ],
      },
      marketing: {
        positioningStatement:
          "For commercial electric fleet operators struggling with high peak utility tariffs and battery anxiety, EcoFleet is the autonomous telematics copilot that cuts energy costs by 28% and guarantees zero delivery delays.",
        goBorderStrategy:
          "Bottom-up regional depot acquisition targeting logistics fleets with 15-100 electric vans across California, New York, and UK clean-air zones. Offer a 30-day zero-risk ROI audit using historical telematics files.",
        acquisitionChannels: [
          {
            channel: "Telematics Marketplace App Stores (Geotab Marketplace / Samsara)",
            strategy: "List certified native integration plugin to capture high-intent fleet managers actively browsing EV add-ons.",
            expectedCac: "$850",
            timeframe: "Month 1 - Month 6",
          },
          {
            channel: "Targeted Account-Based Marketing (ABM) for Fleet VPs",
            strategy: "Personalized video teardowns demonstrating estimated electricity bill savings using satellite depot imagery.",
            expectedCac: "$1,600",
            timeframe: "Month 3 - Month 12",
          },
          {
            channel: "Industry Conferences & Commercial EV Expos (ACT Expo, GreenBiz)",
            strategy: "Live booth demonstrations with interactive depot load balancing simulator.",
            expectedCac: "$2,200",
            timeframe: "Quarterly",
          },
        ],
        launchMilestones: [
          {
            week: "Week 1-2",
            activity: "Launch interactive Fleet Energy Savings Calculator landing page",
            deliverable: "50+ qualified inbound logistics demo bookings",
          },
          {
            week: "Week 3-4",
            activity: "Release Benchmark Report: 'The Hidden $40k Electric Fleet Demand Charge Trap'",
            deliverable: "Syndicated press coverage in FreightWaves and Commercial Fleet News",
          },
          {
            week: "Week 5-8",
            activity: "Co-marketing webinar with premier EV charger installer network",
            deliverable: "15 signed pilot letters of intent (LOI)",
          },
        ],
        contentGrowthLoops: [
          "Automated Monthly Carbon Reduction Certificate: Fleets share auto-generated PDF badge on LinkedIn and CSR reports",
          "Refer-a-Depot Partner Incentive: Commercial electricians receive 10% recurring margin for each depot activated",
        ],
      },
      finance: {
        monetizationModel:
          "Tiered B2B SaaS subscription billed per connected vehicle per month, plus an annual performance fee on utility demand-response cash back.",
        pricingTiers: [
          {
            tier: "Starter Fleet",
            price: "$29 / vehicle / mo",
            features: ["Up to 20 vehicles", "Basic smart charging scheduler", "Daily battery health logs", "Standard email support"],
            targetAudience: "Small local couriers & independent logistics contractors",
          },
          {
            tier: "Pro Fleet (Most Popular)",
            price: "$49 / vehicle / mo",
            features: [
              "Up to 100 vehicles",
              "Dynamic weather & route range predictor",
              "Real-time utility tariff peak shaving",
              "Geotab & Samsara auto-sync",
              "15-minute SLA support",
            ],
            targetAudience: "Mid-sized urban delivery logistics operations",
          },
          {
            tier: "Enterprise Grid",
            price: "Custom ($79+ / vehicle / mo)",
            features: [
              "Unlimited vehicles & multi-depot grid load balancing",
              "Automated utility demand-response rebate arbitrage (85/15 revenue share)",
              "Dedicated account engineer & custom ERP integration",
              "SOC-2 Type II audit logs",
            ],
            targetAudience: "National couriers, postal operators, and municipal transit fleets",
          },
        ],
        unitEconomics: [
          {
            metric: "Average Contract Value (ACV)",
            projectedValue: "$23,520 / yr",
            context: "Based on average 40-vehicle fleet at $49/vehicle/mo",
          },
          {
            metric: "Customer Acquisition Cost (CAC)",
            projectedValue: "$3,800",
            context: "Blended outbound ABM and marketplace channel cost",
          },
          {
            metric: "Lifetime Value (LTV)",
            projectedValue: "$70,560",
            context: "Assumes 36-month customer lifespan with < 1% logo churn",
          },
          {
            metric: "LTV / CAC Ratio",
            projectedValue: "18.5x",
            context: "Highly capital-efficient due to strong contract retention and fleet vehicle expansion",
          },
        ],
        monthlyProjections: [
          { month: "Month 1", users: 50, mrr: "$2,450", burnRate: "$14,000" },
          { month: "Month 3", users: 180, mrr: "$8,820", burnRate: "$16,500" },
          { month: "Month 6", users: 520, mrr: "$25,480", burnRate: "$22,000" },
          { month: "Month 9", users: 1100, mrr: "$53,900", burnRate: "$31,000" },
          { month: "Month 12", users: 2200, mrr: "$107,800", burnRate: "$45,000" },
        ],
        runwayAndBreakeven: {
          estimatedRunway: "14 Months on $200k Pre-Seed Capital",
          breakevenHorizon: "Month 7 (Estimated MRR surpasses monthly fixed burn at ~460 connected vans)",
          capitalRequirement: "$150,000 - $250,000 Initial Seed for engineering core OCPP adapter & sales",
        },
      },
    },
  },
  {
    id: "proj-medscribe-102",
    title: "MedScribe Ambient Copilot",
    idea: "Ambient voice AI assistant for multi-specialty outpatient clinics that listens during doctor-patient consultations and generates structured EHR progress notes and billing codes in 10 seconds.",
    industry: "HealthTech",
    targetAudience: "Outpatient clinical physicians, private practices, and specialty clinics",
    budget: "$10,000 - $50,000 (Pre-Seed / Angel)",
    platform: "Web Application (SaaS)",
    createdAt: "2026-10-08",
    status: "Ready",
    isDemo: true,
    blueprint: {
      ceo: {
        executiveSummary:
          "MedScribe eliminates the 2.5 hours of daily 'pajama time' physicians spend on medical charting. By passively listening to patient consultations and converting unstructured clinician dialogue into compliant SOAP notes with ICD-10 suggestions, MedScribe restores doctor-patient eye contact and reduces physician burnout.",
        problemStatement:
          "Physicians spend up to 2 hours documenting EHR entries for every 1 hour of clinical face time, causing unprecedented clinician burnout and limiting daily patient consultation throughput.",
        solutionOverview:
          "HIPAA-compliant ambient acoustic listener running on standard clinic browsers and mobile devices that formats audio into specialty-tuned SOAP notes ready for 1-click EHR export.",
        valueProposition: [
          "Saves 2.2 hours per doctor per clinic day",
          "Generates 99.1% accurate SOAP notes formatted to individual physician preferences",
          "Automated ICD-10 and CPT coding suggestion to reduce billing claim rejections",
        ],
        strategicObjectives: [
          { quarter: "Q1", goal: "Onboard 20 private cardiology and primary care clinics", kpi: "15,000 consultations documented" },
          { quarter: "Q2", goal: "Integrate direct HL7 / FHIR export to Epic and AthenaHealth", kpi: "< 5s note sync latency" },
        ],
        riskMitigationMatrix: [
          { risk: "HIPAA and patient data privacy liability", severity: "High", mitigation: "Zero-retention audio streaming with BAA-signed HIPAA compliant cloud instances" },
          { risk: "Acoustic noise in busy examination rooms", severity: "Medium", mitigation: "Directional microphone beamforming algorithms and speech diarization" },
        ],
      },
      market: {
        marketSize: {
          tam: "$16.2 Billion",
          sam: "$3.8 Billion",
          som: "$290 Million",
          description: "Healthcare ambient clinical intelligence is one of the fastest growing AI subsectors, driven by physician shortage and administrative burden.",
        },
        customerPersonas: [
          {
            name: "Dr. Sarah Lin, MD",
            role: "Independent Family Medicine Physician",
            painPoints: ["Finishing clinic notes at 9 PM every night", "Carrying laptop between patient rooms creating poor rapport"],
            buyingMotivation: "Wants to go home at 5:30 PM to have dinner with family.",
          },
        ],
        competitors: [
          {
            name: "Nuance DAX Copilot",
            type: "Direct",
            strengths: "Microsoft backing and hospital health system contracts",
            weaknesses: "Expensive ($600+/month), slow 6-month enterprise procurement cycles",
            ourDifferentiator: "Self-serve onboarding in 3 minutes at $99/mo with zero hardware requirements",
          },
        ],
        marketTailwinds: ["Federal CMS burden-reduction initiatives", "Widespread patient acceptance of ambient recording technologies"],
      },
      product: {
        corePhilosophy: "Invisible technology. The doctor should never have to touch a keyboard while talking with a patient.",
        mvpFeatures: [
          { feature: "One-Click Ambient Recording", description: "Browser-based instant mic capture with pause/resume", priority: "Must Have" },
          { feature: "Specialty SOAP Note Formatter", description: "Selectable templates (Cardiology, Pediatrics, General)", priority: "Must Have" },
          { feature: "FHIR / Copy-Paste Bridge", description: "Formatted markdown or direct clipboard copy to any EHR", priority: "Must Have" },
        ],
        v2Roadmap: ["Bi-directional EHR patient schedule sync", "Patient post-visit instruction summary email generator"],
        userJourney: [
          { step: 1, title: "Start Encounter", userAction: "Click 'Record Visit' in web app", systemResponse: "Mic activates with visual live waveform" },
          { step: 2, title: "Consultation", userAction: "Doctor speaks naturally with patient", systemResponse: "Real-time speech-to-text diarization" },
          { step: 3, title: "Approve Note", userAction: "Click 'Generate Note'", systemResponse: "Complete SOAP note generated in 8 seconds" },
        ],
        designPrinciples: ["High legibility clinical typography", "Zero distraction minimal interface", "Audible start/stop chime"],
      },
      architecture: {
        techStack: [
          { category: "Web Client", recommendation: "Next.js 16 + Web Audio API", rationale: "Native browser audio recording with zero plugins required" },
          { category: "Backend Processing", recommendation: "FastAPI + WebSockets + Python", rationale: "Streaming audio chunk transport with minimal latency" },
          { category: "Clinical LLM", recommendation: "Google Gemini 2.0 Flash (Medical System Prompt)", rationale: "Fast generation with strong structured schema conformance" },
        ],
        architectureSummary: "Client streams compressed Opus audio chunks over WebSockets to audio transcription pipeline, which then feeds the structured SOAP generator LLM.",
        coreServices: [
          { service: "Acoustic Stream Ingestion", purpose: "Receives Opus audio buffers", protocol: "Secure WebSockets (WSS)" },
          { service: "Clinical Note Synthesizer", purpose: "Extracts subjective, objective, assessment, and plan sections", protocol: "REST" },
        ],
        databaseSchemaPreview: [
          { table: "clinicians", keyFields: ["id", "npi_number", "specialty", "template_preferences"] },
          { table: "clinical_notes", keyFields: ["id", "clinician_id (FK)", "created_at", "soap_json", "status"] },
        ],
        securityAndScalability: ["End-to-end encrypted audio in transit (TLS 1.3)", "No persistent storage of raw audio files post-transcription"],
      },
      marketing: {
        positioningStatement: "The ambient AI scribe designed for independent physicians who value their evening freedom.",
        goBorderStrategy: "Direct self-serve product-led growth (PLG) with a 14-day free trial (50 free patient encounters).",
        acquisitionChannels: [
          { channel: "Medical Specialty Subreddits & Physician Communities", strategy: "Physician founder sharing genuine time-savings workflows", expectedCac: "$120", timeframe: "Immediate" },
          { channel: "Physician Referral Viral Loop", strategy: "Give 1 month free for both inviting clinician and colleague", expectedCac: "$60", timeframe: "Ongoing" },
        ],
        launchMilestones: [
          { week: "Week 1-3", activity: "Closed beta with 15 community physicians", deliverable: "Attain 85%+ NPS score" },
        ],
        contentGrowthLoops: ["Weekly 'Pajama Time Saved' milestone badge shared on professional networks"],
      },
      finance: {
        monetizationModel: "Per-seat monthly subscription with tiers based on consultation volume.",
        pricingTiers: [
          { tier: "Solo Practice", price: "$99 / clinician / mo", features: ["Up to 150 encounters/mo", "Standard SOAP notes", "Email support"], targetAudience: "Solo practitioners" },
          { tier: "Clinic Unlimited", price: "$189 / clinician / mo", features: ["Unlimited encounters", "Custom EHR templates", "ICD-10 coding", "Priority phone support"], targetAudience: "Group practices" },
        ],
        unitEconomics: [
          { metric: "Gross Margin", projectedValue: "88%", context: "Low speech-to-text and LLM token processing cost per visit" },
          { metric: "LTV / CAC", projectedValue: "14.2x", context: "Extremely low churn once clinic habits form" },
        ],
        monthlyProjections: [
          { month: "Month 1", users: 15, mrr: "$1,485", burnRate: "$8,000" },
          { month: "Month 6", users: 160, mrr: "$22,400", burnRate: "$14,000" },
          { month: "Month 12", users: 650, mrr: "$91,000", burnRate: "$25,000" },
        ],
        runwayAndBreakeven: {
          estimatedRunway: "12 Months on $50,000 Angel funding",
          breakevenHorizon: "Month 5",
          capitalRequirement: "$35,000 initial MVP build & legal BAA compliance review",
        },
      },
    },
  },
  {
    id: "proj-legalclauser-204",
    title: "ClauseScan AI",
    idea: "Automated contract review and redlining tool tailored for solo startup founders and freelancers, spotting toxic indemnity, IP ownership traps, and uncapped liability in seconds.",
    industry: "AI & Developer Tools",
    targetAudience: "Early-stage founders, freelancers, and creative agency owners signing customer MSAs",
    budget: "< $10,000 (Bootstrapped)",
    platform: "Web Application (SaaS)",
    createdAt: "2026-10-05",
    status: "Ready",
    isDemo: true,
    blueprint: {
      ceo: {
        executiveSummary:
          "ClauseScan levels the legal playing field for startup founders who cannot afford $850/hr legal retainer fees. By automatically scanning commercial agreements, NDAs, and Master Services Agreements, ClauseScan flags one-sided liabilities and suggests founder-friendly fallback clauses in plain English.",
        problemStatement: "Over 82% of early-stage founders sign customer MSAs without legal review, unknowingly accepting uncapped indemnification and broad IP assignment clauses.",
        solutionOverview: "A sleek drag-and-drop contract analysis tool providing instant risk-scored clause breakdowns and Word/PDF exportable redlines.",
        valueProposition: ["Instant 10-second contract risk score", "Plain-English explanation of legalese", "1-click copyable fallback negotiation clauses"],
        strategicObjectives: [
          { quarter: "Q1", goal: "Scan 5,000 contracts across 800 active startup users", kpi: "4.8/5 user satisfaction" },
        ],
        riskMitigationMatrix: [
          { risk: "Unauthorized Practice of Law (UPL) regulation", severity: "High", mitigation: "Clear disclaimers that product provides legal intelligence and risk detection, not formal attorney representation" },
        ],
      },
      market: {
        marketSize: {
          tam: "$11.5 Billion",
          sam: "$2.1 Billion",
          som: "$140 Million",
          description: "Rapidly expanding LegalTech automation market specifically addressing the underserved SMB and solo founder segment.",
        },
        customerPersonas: [
          {
            name: "Alex Rivera",
            role: "Founder, B2B SaaS Startup",
            painPoints: ["Enterprise buyer sent 32-page MSA that needs signing to close deal", "Law firm quoted $3,500 to review it"],
            buyingMotivation: "Needs to close deal quickly without signing away company IP.",
          },
        ],
        competitors: [
          {
            name: "Robin AI / Ironclad",
            type: "Direct",
            strengths: "Enterprise legal department focus",
            weaknesses: "Expensive annual enterprise contracts ($20k+)",
            ourDifferentiator: "Self-serve pay-per-contract ($19) or $39/mo subscription for small businesses",
          },
        ],
        marketTailwinds: ["Proliferation of complex vendor procurement terms in enterprise tech buying"],
      },
      product: {
        corePhilosophy: "Clarity over complexity. Highlight what can hurt you in bright red, tell you why, and give you the exact counter-clause to send back.",
        mvpFeatures: [
          { feature: "PDF / DOCX Drag-and-Drop Ingest", description: "Parses text and contract structure seamlessly", priority: "Must Have" },
          { feature: "Traffic-Light Risk Scoring", description: "Red / Yellow / Green badges on each clause", priority: "Must Have" },
          { feature: "One-Click Redline Generator", description: "Export tracked-changes DOCX ready for client reply", priority: "Must Have" },
        ],
        v2Roadmap: ["Multi-document playbook comparison", "Email client add-in to scan contract attachments automatically"],
        userJourney: [
          { step: 1, title: "Upload MSA", userAction: "Drag customer agreement into browser", systemResponse: "Document parsed into indexed clauses" },
          { step: 2, title: "Review Risks", userAction: "Inspect highlighted Red high-risk items", systemResponse: "Displays plain explanation and recommended counter-clause" },
          { step: 3, title: "Export Counter", userAction: "Click 'Download Redlined DOCX'", systemResponse: "Generates clean tracked-changes file" },
        ],
        designPrinciples: ["Side-by-side original vs counter-clause view", "Clean readable legal serif/sans contrast"],
      },
      architecture: {
        techStack: [
          { category: "Frontend", recommendation: "Next.js 16 + Tailwind CSS", rationale: "Fast rendering of large document clause lists" },
          { category: "Backend", recommendation: "FastAPI + Python + PDFMiner", rationale: "Accurate PDF text extraction and sentence chunking" },
          { category: "LLM", recommendation: "Google Gemini 2.0 Flash", rationale: "Large 1M token context window for 50+ page legal agreements" },
        ],
        architectureSummary: "Document text extractor passes chunked clauses to Gemini with customized legal analysis prompts, returning structured risk cards.",
        coreServices: [
          { service: "Document Extraction Engine", purpose: "Converts PDF/DOCX into clean clause AST", protocol: "REST" },
          { service: "Risk Analysis Engine", purpose: "Scores clause risks and provides counter-edits", protocol: "FastAPI Router" },
        ],
        databaseSchemaPreview: [
          { table: "documents", keyFields: ["id", "user_id", "filename", "overall_risk_score", "created_at"] },
          { table: "clause_analyses", keyFields: ["id", "doc_id (FK)", "clause_type", "risk_level", "original_text", "suggested_text"] },
        ],
        securityAndScalability: ["Zero document data retention after analysis unless explicitly saved by user"],
      },
      marketing: {
        positioningStatement: "The AI contract guardian for founders who don't have $1,000/hr lawyers.",
        goBorderStrategy: "Free contract risk audit tool (first 2 contracts free) shared in startup communities.",
        acquisitionChannels: [
          { channel: "Product Hunt & Hacker News Launch", strategy: "Showcase live demo scanning standard YC SAFE and typical enterprise MSA", expectedCac: "$45", timeframe: "Launch" },
        ],
        launchMilestones: [
          { week: "Week 1", activity: "Public launch on Product Hunt", deliverable: "Top 3 Product of the Day" },
        ],
        contentGrowthLoops: ["'Red Flag of the Week' breakdown of real predatory contract clauses on X / Twitter"],
      },
      finance: {
        monetizationModel: "Freemium with $39/mo Pro plan or $19 single contract passes.",
        pricingTiers: [
          { tier: "Pay As You Go", price: "$19 / contract", features: ["Full risk report", "Tracked-changes DOCX export", "Single scan"], targetAudience: "Infrequent freelancers" },
          { tier: "Founder Pro", price: "$39 / month", features: ["Unlimited scans", "Custom negotiation playbook", "Priority support"], targetAudience: "Active SaaS founders & agencies" },
        ],
        unitEconomics: [
          { metric: "Gross Margin", projectedValue: "92%", context: "Negligible document parsing overhead" },
          { metric: "Payback Period", projectedValue: "< 1 month", context: "Instant value delivered on first saved legal hour" },
        ],
        monthlyProjections: [
          { month: "Month 1", users: 40, mrr: "$1,560", burnRate: "$3,000" },
          { month: "Month 6", users: 380, mrr: "$14,820", burnRate: "$6,500" },
          { month: "Month 12", users: 1200, mrr: "$46,800", burnRate: "$12,000" },
        ],
        runwayAndBreakeven: {
          estimatedRunway: "Self-sustaining (Bootstrapped)",
          breakevenHorizon: "Month 3",
          capitalRequirement: "$5,000 for domain, landing page, and baseline infrastructure",
        },
      },
    },
  },
];
