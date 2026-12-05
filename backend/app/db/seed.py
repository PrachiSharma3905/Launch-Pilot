"""Seed default startup projects if database is empty."""

from sqlalchemy.orm import Session
from app.models.project import Project


def seed_initial_projects(db: Session) -> None:
    """Populate database with sample startup projects if table is empty."""


    sample_projects = [
        {
            "id": "proj-fleetai-991",
            "name": "EcoFleet Intelligence",
            "startup_idea": "An AI-powered fleet routing and telemetry copilot that helps electric and hybrid commercial vans cut charging idle times and battery degradation by 34%.",
            "industry": "Climate & CleanTech",
            "target_audience": "Mid-sized urban delivery logistics managers & fleet owners (10-150 vehicles)",
            "platform": "Web Application (SaaS)",
            "budget": "$50,000 - $250,000 (Seed Funded)",
            "created_at": "2026-10-10",
            "execution_status": "completed",
            "agent_outputs": {
                "ceo": {
                    "executiveSummary": "EcoFleet Intelligence transforms commercial electric vehicle operations from reactive charging nightmares into predictive, profit-maximizing logistics. By bridging vehicle CAN-bus telemetry, real-time grid spot pricing, and dynamic dispatch routes, EcoFleet empowers commercial operators to cut energy expenditures by 28% and extend battery lifespan by 2.4 years.",
                    "problemStatement": "Urban delivery fleets electrifying under municipal clean-air mandates face severe operational friction: sudden peak-hour charging rate spikes, unexpected midday battery depletion leading to delayed deliveries, and rapid battery capacity degradation.",
                    "solutionOverview": "An autonomous fleet energy telemetry copilot that ingests real-time battery state-of-health, weather forecasts, route elevation, and electricity tariff data to orchestrate optimal depot charging windows and mid-route top-ups without missing delivery SLAs.",
                    "valueProposition": [
                        "28% reduction in fleet kWh charging expenses through automated off-peak energy scheduling",
                        "Elimination of mid-day battery stranding events via predictive range modeling",
                        "Extend battery replacement warranty cycles by up to 30%",
                        "Turnkey telematics integration with Geotab, Samsara, and standard OBD-II dongles in under 15 minutes",
                    ],
                    "strategicObjectives": [
                        {"quarter": "Q1 2027", "goal": "Pilot with 5 regional delivery operators covering 250 active commercial vans", "kpi": "Zero delivery SLA breaches; 94% telemetry uptime"},
                        {"quarter": "Q2 2027", "goal": "Integrate automated utility demand-response rebate API for grid payouts", "kpi": "$1,200 annual ancillary revenue generated per vehicle"},
                    ],
                    "riskMitigationMatrix": [
                        {"risk": "Fleet telematics API fragmentation across older OEM hardware", "severity": "High", "mitigation": "Develop hardware-agnostic ingestion pipelines using open telematics standards."},
                    ],
                },
                "market": {
                    "marketSize": {"tam": "$28.4 Billion", "sam": "$6.2 Billion", "som": "$480 Million", "description": "Expanding commercial EV telematics market at 26.8% CAGR."},
                    "customerPersonas": [{"name": "Marcus Vance", "role": "VP of Fleet Operations", "painPoints": ["Blindsided by demand charges", "Driver battery anxiety"], "buyingMotivation": "Must achieve carbon-neutral targets while lowering TCO"}],
                    "competitors": [{"name": "Samsara EV Module", "type": "Direct", "strengths": "Brand recognition", "weaknesses": "Lacks deep battery degradation models", "ourDifferentiator": "Proprietary battery equity preservation"}],
                    "marketTailwinds": ["Clean Air mandates", "ISO 15118 standardization"],
                },
                "product": {
                    "corePhilosophy": "Zero cognitive load for drivers; mathematical certainty for depot managers.",
                    "mvpFeatures": [
                        {"feature": "Depot Smart Charge Scheduler", "description": "Auto-sequences overnight vehicle plug-in queues", "priority": "Must Have"},
                        {"feature": "Dynamic Range Predictor", "description": "Calculates range factoring payload and elevation", "priority": "Must Have"},
                    ],
                    "v2Roadmap": ["V2G bidirectional power dispatch", "Predictive parts maintenance"],
                    "userJourney": [{"step": 1, "title": "Connect Telematics", "userAction": "Enters Geotab API key", "systemResponse": "Auto-discovers 38 delivery vans"}],
                    "designPrinciples": ["Clear visual hierarchy", "Sub-second map telemetry", "High-contrast themes"],
                },
                "architecture": {
                    "techStack": [
                        {"category": "Frontend UI", "recommendation": "Next.js 16 + React 19 + Tailwind CSS", "rationale": "High performance server-rendered dashboards"},
                        {"category": "Backend Engine", "recommendation": "FastAPI + Python 3.12 + SQLAlchemy", "rationale": "High throughput async I/O"},
                    ],
                    "architectureSummary": "Event-driven microservices architecture where vehicle telematics gateways stream telemetry every 15 seconds.",
                    "coreServices": [{"service": "Telemetry Gateway", "purpose": "Validates and ingests CAN-bus packets", "protocol": "WebSockets / HTTPS"}],
                    "databaseSchemaPreview": [{"table": "vehicles", "keyFields": ["id (PK)", "vin", "capacity_kwh", "soh_pct"]}],
                    "securityAndScalability": ["Role-Based Access Control", "mTLS for external telematics webhooks"],
                },
                "marketing": {
                    "positioningStatement": "For commercial electric fleet operators struggling with high peak utility tariffs and battery anxiety, EcoFleet is the autonomous telematics copilot that cuts energy costs by 28% and guarantees zero delivery delays.",
                    "goBorderStrategy": "Bottom-up regional depot acquisition targeting fleets with 15-100 electric vans.",
                    "acquisitionChannels": [{"channel": "Telematics Marketplace App Stores", "strategy": "Listed on Geotab and Samsara", "expectedCac": "$850", "timeframe": "Month 1-6"}],
                    "launchMilestones": [{"week": "Week 1-2", "activity": "Launch interactive Fleet Energy Savings Calculator", "deliverable": "50+ qualified inbound leads"}],
                    "contentGrowthLoops": ["Monthly Carbon Reduction Certificate shared on LinkedIn"],
                },
                "finance": {
                    "monetizationModel": "Tiered B2B SaaS subscription billed per connected vehicle per month.",
                    "pricingTiers": [
                        {"tier": "Starter Fleet", "price": "$29 / vehicle / mo", "features": ["Up to 20 vehicles", "Smart scheduler"], "targetAudience": "Small couriers"},
                        {"tier": "Pro Fleet", "price": "$49 / vehicle / mo", "features": ["Up to 100 vehicles", "Dynamic range predictor"], "targetAudience": "Mid-sized urban fleets"},
                    ],
                    "unitEconomics": [
                        {"metric": "Average Contract Value (ACV)", "projectedValue": "$23,520 / yr", "context": "40 vehicles at $49/mo"},
                        {"metric": "LTV / CAC Ratio", "projectedValue": "18.5x", "context": "Strong contract retention"},
                    ],
                    "monthlyProjections": [{"month": "Month 1", "users": 50, "mrr": "$2,450", "burnRate": "$14,000"}, {"month": "Month 12", "users": 2200, "mrr": "$107,800", "burnRate": "$45,000"}],
                    "runwayAndBreakeven": {"estimatedRunway": "14 Months on $200k Pre-Seed", "breakevenHorizon": "Month 7", "capitalRequirement": "$150,000 - $250,000 Seed"},
                },
            },
        },
        {
            "id": "proj-medscribe-102",
            "name": "MedScribe Ambient Copilot",
            "startup_idea": "Ambient voice AI assistant for multi-specialty outpatient clinics that listens during doctor-patient consultations and generates structured EHR progress notes and billing codes in 10 seconds.",
            "industry": "HealthTech",
            "target_audience": "Outpatient clinical physicians, private practices, and specialty clinics",
            "platform": "Web Application (SaaS)",
            "budget": "$10,000 - $50,000 (Pre-Seed / Angel)",
            "created_at": "2026-10-08",
            "execution_status": "completed",
            "agent_outputs": {
                "ceo": {
                    "executiveSummary": "MedScribe eliminates the 2.5 hours of daily 'pajama time' physicians spend on medical charting. By passively listening to patient consultations and converting unstructured clinician dialogue into compliant SOAP notes, MedScribe restores doctor-patient eye contact.",
                    "problemStatement": "Physicians spend up to 2 hours documenting EHR entries for every 1 hour of clinical face time, causing unprecedented clinician burnout.",
                    "solutionOverview": "HIPAA-compliant ambient acoustic listener running on standard clinic browsers that formats audio into specialty-tuned SOAP notes ready for 1-click EHR export.",
                    "valueProposition": ["Saves 2.2 hours per doctor per clinic day", "Generates 99.1% accurate SOAP notes", "Automated ICD-10 coding"],
                    "strategicObjectives": [{"quarter": "Q1", "goal": "Onboard 20 private cardiology clinics", "kpi": "15,000 consultations documented"}],
                    "riskMitigationMatrix": [{"risk": "HIPAA data liability", "severity": "High", "mitigation": "Zero-retention audio streaming with BAA compliance"}],
                },
                "market": {
                    "marketSize": {"tam": "$16.2 Billion", "sam": "$3.8 Billion", "som": "$290 Million", "description": "Healthcare ambient intelligence market expansion."},
                    "customerPersonas": [{"name": "Dr. Sarah Lin, MD", "role": "Family Medicine Physician", "painPoints": ["Finishing clinic notes at 9 PM"], "buyingMotivation": "Wants to go home at 5:30 PM"}],
                    "competitors": [{"name": "Nuance DAX Copilot", "type": "Direct", "strengths": "Microsoft backing", "weaknesses": "Expensive enterprise sales cycles", "ourDifferentiator": "Self-serve onboarding in 3 minutes at $99/mo"}],
                    "marketTailwinds": ["CMS burden-reduction initiatives"],
                },
                "product": {
                    "corePhilosophy": "Invisible technology. The doctor never touches a keyboard while talking with a patient.",
                    "mvpFeatures": [{"feature": "One-Click Ambient Recording", "description": "Instant mic capture", "priority": "Must Have"}],
                    "v2Roadmap": ["Bi-directional EHR patient schedule sync"],
                    "userJourney": [{"step": 1, "title": "Start Encounter", "userAction": "Clicks Record Visit", "systemResponse": "Mic activates with live waveform"}],
                    "designPrinciples": ["High legibility clinical typography", "Zero distraction minimal interface"],
                },
                "architecture": {
                    "techStack": [{"category": "Web Client", "recommendation": "Next.js 16 + Web Audio API", "rationale": "Native browser audio recording"}],
                    "architectureSummary": "Client streams compressed Opus audio chunks over WebSockets to transcription pipeline.",
                    "coreServices": [{"service": "Acoustic Stream Ingestion", "purpose": "Receives audio buffers", "protocol": "WebSockets"}],
                    "databaseSchemaPreview": [{"table": "clinical_notes", "keyFields": ["id", "clinician_id", "created_at", "soap_json"]}],
                    "securityAndScalability": ["End-to-end encrypted audio in transit (TLS 1.3)"],
                },
                "marketing": {
                    "positioningStatement": "The ambient AI scribe designed for independent physicians who value their evening freedom.",
                    "goBorderStrategy": "Direct self-serve product-led growth with a 14-day free trial.",
                    "acquisitionChannels": [{"channel": "Medical Specialty Communities", "strategy": "Physician founder sharing time-savings workflows", "expectedCac": "$120", "timeframe": "Immediate"}],
                    "launchMilestones": [{"week": "Week 1-3", "activity": "Closed beta with 15 physicians", "deliverable": "85%+ NPS score"}],
                    "contentGrowthLoops": ["Weekly Pajama Time Saved milestone badge"],
                },
                "finance": {
                    "monetizationModel": "Per-seat monthly subscription with tiers based on consultation volume.",
                    "pricingTiers": [{"tier": "Solo Practice", "price": "$99 / mo", "features": ["Up to 150 encounters/mo", "Standard SOAP notes"], "targetAudience": "Solo doctors"}],
                    "unitEconomics": [{"metric": "Gross Margin", "projectedValue": "88%", "context": "Low speech-to-text token processing cost"}],
                    "monthlyProjections": [{"month": "Month 1", "users": 15, "mrr": "$1,485", "burnRate": "$8,000"}, {"month": "Month 12", "users": 650, "mrr": "$91,000", "burnRate": "$25,000"}],
                    "runwayAndBreakeven": {"estimatedRunway": "12 Months on $50k Angel funding", "breakevenHorizon": "Month 5", "capitalRequirement": "$35,000 MVP build"},
                },
            },
        },
        {
            "id": "proj-legalclauser-204",
            "name": "ClauseScan AI",
            "startup_idea": "Automated contract review and redlining tool tailored for solo startup founders and freelancers, spotting toxic indemnity, IP ownership traps, and uncapped liability in seconds.",
            "industry": "AI & Developer Tools",
            "target_audience": "Early-stage founders, freelancers, and creative agency owners signing customer MSAs",
            "platform": "Web Application (SaaS)",
            "budget": "< $10,000 (Bootstrapped)",
            "created_at": "2026-10-05",
            "execution_status": "completed",
            "agent_outputs": {
                "ceo": {
                    "executiveSummary": "ClauseScan levels the legal playing field for startup founders who cannot afford $850/hr legal retainer fees. By automatically scanning commercial agreements and NDAs, ClauseScan flags one-sided liabilities and suggests founder-friendly fallback clauses in plain English.",
                    "problemStatement": "Over 82% of early-stage founders sign customer MSAs without legal review, unknowingly accepting uncapped indemnification and broad IP assignment clauses.",
                    "solutionOverview": "A sleek drag-and-drop contract analysis tool providing instant risk-scored clause breakdowns and Word/PDF exportable redlines.",
                    "valueProposition": ["Instant 10-second contract risk score", "Plain-English explanation of legalese", "1-click copyable fallback negotiation clauses"],
                    "strategicObjectives": [{"quarter": "Q1", "goal": "Scan 5,000 contracts across 800 active founders", "kpi": "4.8/5 user satisfaction"}],
                    "riskMitigationMatrix": [{"risk": "Unauthorized Practice of Law regulations", "severity": "High", "mitigation": "Clear disclaimers that product provides legal intelligence, not attorney representation"}],
                },
                "market": {
                    "marketSize": {"tam": "$11.5 Billion", "sam": "$2.1 Billion", "som": "$140 Million", "description": "Rapidly expanding LegalTech automation market for SMBs."},
                    "customerPersonas": [{"name": "Alex Rivera", "role": "B2B SaaS Founder", "painPoints": ["Client sent 32-page MSA", "Law firm quoted $3,500"], "buyingMotivation": "Needs to close deal quickly without signing away company IP"}],
                    "competitors": [{"name": "Ironclad / Robin AI", "type": "Direct", "strengths": "Enterprise contracts", "weaknesses": "Expensive annual contracts ($20k+)", "ourDifferentiator": "Self-serve at $39/mo for solo founders"}],
                    "marketTailwinds": ["Proliferation of complex vendor procurement terms in SaaS buying"],
                },
                "product": {
                    "corePhilosophy": "Clarity over complexity. Highlight what can hurt you in bright red, tell you why, and give you the exact counter-clause.",
                    "mvpFeatures": [{"feature": "PDF / DOCX Drag-and-Drop Ingest", "description": "Parses text and contract structure seamlessly", "priority": "Must Have"}],
                    "v2Roadmap": ["Multi-document playbook comparison"],
                    "userJourney": [{"step": 1, "title": "Upload MSA", "userAction": "Drags customer agreement into browser", "systemResponse": "Document parsed into indexed clauses"}],
                    "designPrinciples": ["Side-by-side original vs counter-clause view", "Clean readable legal serif/sans contrast"],
                },
                "architecture": {
                    "techStack": [{"category": "Frontend", "recommendation": "Next.js 16 + Tailwind CSS", "rationale": "Fast rendering of large document clause lists"}],
                    "architectureSummary": "Document text extractor passes chunked clauses to Gemini with customized legal analysis prompts.",
                    "coreServices": [{"service": "Document Extraction Engine", "purpose": "Converts PDF/DOCX into clean clause AST", "protocol": "REST"}],
                    "databaseSchemaPreview": [{"table": "documents", "keyFields": ["id", "filename", "risk_score", "created_at"]}],
                    "securityAndScalability": ["Zero document data retention after analysis unless explicitly saved"],
                },
                "marketing": {
                    "positioningStatement": "The AI contract guardian for founders who don't have $1,000/hr lawyers.",
                    "goBorderStrategy": "Free contract risk audit tool (first 2 contracts free) shared in startup communities.",
                    "acquisitionChannels": [{"channel": "Product Hunt & Hacker News Launch", "strategy": "Live demo scanning standard YC SAFE", "expectedCac": "$45", "timeframe": "Launch"}],
                    "launchMilestones": [{"week": "Week 1", "activity": "Public launch on Product Hunt", "deliverable": "Top 3 Product of the Day"}],
                    "contentGrowthLoops": ["'Red Flag of the Week' breakdown of predatory contract clauses on X / Twitter"],
                },
                "finance": {
                    "monetizationModel": "Freemium with $39/mo Pro plan or $19 single contract passes.",
                    "pricingTiers": [{"tier": "Founder Pro", "price": "$39 / mo", "features": ["Unlimited scans", "Custom negotiation playbook"], "targetAudience": "Active SaaS founders"}],
                    "unitEconomics": [{"metric": "Gross Margin", "projectedValue": "92%", "context": "Negligible document parsing overhead"}],
                    "monthlyProjections": [{"month": "Month 1", "users": 40, "mrr": "$1,560", "burnRate": "$3,000"}, {"month": "Month 12", "users": 1200, "mrr": "$46,800", "burnRate": "$12,000"}],
                    "runwayAndBreakeven": {"estimatedRunway": "Self-sustaining (Bootstrapped)", "breakevenHorizon": "Month 3", "capitalRequirement": "$5,000 for domain and infrastructure"},
                },
            },
        },
        {
            "id": "proj-demo-mediconnect-301",
            "name": "MediConnect – AI Healthcare Companion",
            "startup_idea": "An AI-powered healthcare platform that connects patients with doctors, helps users understand medical reports, manages appointments, tracks health records, and provides personalized wellness recommendations. It aims to make healthcare more accessible and organized.",
            "industry": "HealthTech",
            "target_audience": "Patients, clinics, independent healthcare professionals",
            "platform": "Web Application (SaaS)",
            "budget": "£8,000–£20,000",
            "budget_amount": 14000.0,
            "budget_currency": "GBP",
            "created_at": "2026-12-05",
            "execution_status": "Ready",
            "agent_outputs": {},
        },
        {
            "id": "proj-demo-cropsense-302",
            "name": "CropSense – AI Smart Farming Assistant",
            "startup_idea": "An AI-powered farming assistant that helps farmers identify crop diseases through image analysis, monitor weather conditions, receive irrigation recommendations, analyze soil health, and access crop management suggestions. The platform aims to improve agricultural productivity and reduce farming costs.",
            "industry": "AgriTech",
            "target_audience": "Small and medium-scale farmers, agricultural consultants",
            "platform": "Web Application + Mobile Application",
            "budget": "₹25,00,000–₹50,00,000",
            "budget_amount": 3750000.0,
            "budget_currency": "INR",
            "created_at": "2026-12-05",
            "execution_status": "Ready",
            "agent_outputs": {},
        },
        {
            "id": "proj-demo-tripmate-303",
            "name": "TripMate AI – Intelligent Travel Planner",
            "startup_idea": "An AI-powered travel planning platform that creates personalized travel itineraries based on budget, interests, destination, and trip duration. It recommends hotels, restaurants, attractions, transportation options, and activities while helping users manage their travel expenses.",
            "industry": "TravelTech",
            "target_audience": "Solo travelers, families, students, travel enthusiasts",
            "platform": "Web Application (SaaS)",
            "budget": "€10,000–€25,000",
            "budget_amount": 17500.0,
            "budget_currency": "EUR",
            "created_at": "2026-12-05",
            "execution_status": "Ready",
            "agent_outputs": {},
        },
    ]

    for data in sample_projects:
        if not db.query(Project).filter(Project.id == data["id"]).first():
            project = Project(**data)
            db.add(project)

    db.commit()
