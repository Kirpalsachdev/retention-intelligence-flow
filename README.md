## Author

**Kirpal Sachdev**
[LinkedIn](https://linkedin.com/in/kirpalsachdev) · Singapore

# Retention Intelligence Flow

**A CrewAI Flow that detects customer churn risk and generates proactive retention playbooks — separating deterministic orchestration from AI-powered analysis.**

---

## What It Does

The Retention Intelligence Flow runs a daily pipeline that:

1. **Fetches customer data** from CRM, product analytics, and support platforms
2. **Validates data quality** and flags gaps
3. **Routes intelligently** — clean data proceeds to analysis; poor data gets flagged for review
4. **Deploys a three-agent Crew** for risk scoring, root cause investigation, and strategy generation
5. **Routes actions** to appropriate channels (CSM alerts, automated campaigns, executive reports)
6. **Produces an executive summary** of the run

## Architecture: Flow + Crew

The core design principle: **structure where you need it, intelligence where it matters.**

```
┌─────────────────────────────────────────────────────────────┐
│                   FLOW (Deterministic)                       │
│                                                              │
│  ┌──────────┐   ┌──────────┐   ┌──────────────┐            │
│  │  Fetch    │──▶│ Validate │──▶│  Route on    │            │
│  │  Data     │   │  Data    │   │  Quality     │            │
│  └──────────┘   └──────────┘   └──────┬───────┘            │
│                                  ┌─────┴─────┐              │
│                            Good  │           │  Poor         │
│                            data  ▼           ▼  data         │
│                     ┌────────────────┐  ┌──────────┐        │
│                     │  CREW (AI)     │  │  Flag    │        │
│                     │                │  │  Review  │        │
│                     │  Risk Analyst  │  └──────────┘        │
│                     │       │        │                       │
│                     │       ▼        │                       │
│                     │  Root Cause    │                       │
│                     │  Investigator  │                       │
│                     │       │        │                       │
│                     │       ▼        │                       │
│                     │  Retention     │                       │
│                     │  Strategist    │                       │
│                     └───────┬────────┘                       │
│                             ▼                                │
│                     ┌──────────────┐   ┌──────────────┐     │
│                     │  Route       │──▶│  Executive   │     │
│                     │  Actions     │   │  Summary     │     │
│                     └──────────────┘   └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### Why This Separation Matters

| Step | Type | Why |
|------|------|-----|
| Fetch data | Deterministic | API calls don't need an LLM — just code |
| Validate data | Deterministic | Schema checks are faster and cheaper without AI |
| Route on quality | Router | Simple conditional logic |
| **Risk scoring** | **AI (Crew)** | Requires judgment across multiple signals |
| **Root cause analysis** | **AI (Crew)** | Needs to reason about patterns and anomalies |
| **Strategy generation** | **AI (Crew)** | Creative problem-solving for retention playbooks |
| Route actions | Deterministic | Channel routing is rule-based |
| Executive summary | Deterministic | Template-based aggregation |

This pattern avoids the common anti-pattern of throwing an LLM at every step. Agents are expensive and non-deterministic — deploy them only where judgment actually matters.

## The Crew

### Agents

| Agent | Role | LLM |
|-------|------|-----|
| **Risk Analyst** | Scores accounts on a 0–100 risk scale using usage trends, support patterns, contract timing, and engagement signals | Claude Haiku (fast, structured scoring) |
| **Root Cause Investigator** | Analyses high-risk accounts to identify the underlying drivers of churn risk | Claude Sonnet (deeper reasoning) |
| **Retention Strategist** | Generates personalised retention playbooks with specific actions, timing, and success metrics | Claude Sonnet (creative strategy) |

### Task Flow

The crew operates as a **sequential pipeline** — each agent's output feeds the next:

1. **Risk Analyst** produces a scored and ranked account list
2. **Root Cause Investigator** receives the high-risk accounts and investigates each one
3. **Retention Strategist** takes the root cause findings and builds actionable playbooks

### Tools

| Tool | Purpose |
|------|---------|
| `FetchCustomerDataTool` | Retrieves account health metrics (usage, NPS, support tickets) |
| `FetchAccountDetailTool` | Deep-dives into a specific account's full history |
| `FetchSupportTicketThemesTool` | Analyses support ticket themes to surface recurring issues |

*In this prototype, tools return mock data. In production, these connect to Salesforce, Zendesk, and product analytics APIs via CrewAI's native integrations.*

## How to Run

### Prerequisites
- Python 3.10+
- [CrewAI CLI](https://docs.crewai.com/installation)
- An [Anthropic API key](https://console.anthropic.com/)

### Setup

```bash
# Clone the repo
git clone https://github.com/kirpalsachdev/retention-intelligence-flow.git
cd retention-intelligence-flow

# Install dependencies
crewai install

# Add your API key
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

### Run

```bash
# Visualise the flow architecture
crewai flow plot
open crewai_flow_plot.html

# Execute the full pipeline
crewai run
```

### Sample Output

The flow produces:
- **Risk-scored account list** with 0–100 scores and priority tiers
- **Root cause analysis** for each high-risk account
- **Retention playbooks** with specific actions, owners, timelines, and success metrics
- **Executive summary** with aggregate statistics and recommendations

## Business Context

This prototype translates real enterprise experience into an agentic AI architecture:

- **Inspired by:** Running customer retention operations across a 400+ person global Customer Success organisation, where early identification of at-risk accounts and proactive intervention directly impacted $10M+ in annual retention
- **The problem it solves:** CSMs are reactive — they find out about churn risk too late. This flow shifts the model to proactive, data-driven intervention by combining signals that no single human could monitor at scale
- **Architecture choices compound:** Separating deterministic orchestration from AI-powered analysis means the predictable parts are fast, cheap, and testable, while AI is deployed where its judgment creates real value

## Stack

- **Framework:** CrewAI (Flow + Crew architecture)
- **LLM:** Anthropic Claude (Sonnet for reasoning, Haiku for scoring)
- **Language:** Python 3.12
- **Package Manager:** uv (via CrewAI CLI)



---

*Built as a portfolio prototype demonstrating agentic AI architecture for customer retention. Mock data is used throughout — no real customer information is included.*
