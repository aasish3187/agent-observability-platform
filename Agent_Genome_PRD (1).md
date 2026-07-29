# Product Requirements Document (PRD)
## Agent Genome — The Observability & Governance Layer for Enterprise AI Agents

**Version:** 1.0
**Owner:** [Your Name]
**Status:** Draft — for build via Antigravity
**Last Updated:** July 27, 2026

---

## 1. Executive Summary

Agent Genome is an **observability, governance, and optimization platform for AI agents** — the "Datadog + GitHub + Google Maps for AI agents."

As organizations move from a handful of chatbots to hundreds or thousands of autonomous agents, nobody can answer basic operational questions: which agents exist, what they access, how much they cost, whether they're safe, and why they failed. Agent Genome discovers every agent in an environment, builds a live dependency graph of models/tools/data, and provides monitoring, cost optimization, security enforcement, and audit trails — without replacing or orchestrating the agents themselves.

This PRD scopes a buildable MVP, not the full 6–9 month vision, so it can be shipped incrementally and demoed early.

---

## 2. Problem Statement

**Core problem:** Organizations are creating AI agents faster than they can discover, understand, secure, or optimize them ("agent sprawl").

Symptoms this product addresses:
- No inventory of which agents exist or what they do
- No visibility into which tools, APIs, or data an agent touches
- No way to detect duplicate/redundant agents
- No cost attribution per agent, task, or model
- No early warning when an agent's behavior, cost, or failure rate changes
- No security boundary enforcement (agents silently gaining access to data outside their scope)
- No audit trail for autonomous decisions (compliance risk)

**Non-goal:** Agent Genome does **not** build or orchestrate agents (not a LangGraph/CrewAI competitor). It observes and governs agents built with any framework.

---

## 3. Target Users

| Persona | Need |
|---|---|
| Platform/AI Engineering Lead | Inventory + dependency graph of all agents in the org |
| Engineering Manager | Root-cause a failing agent in minutes, not days |
| Finance/FinOps | Per-agent, per-model cost attribution and optimization |
| Security/Compliance | Enforce data-access scope, generate audit trails |
| Individual Developer | Check if their new agent duplicates an existing one before building |

---

## 4. Goals & Success Metrics

| Goal | Metric (MVP demo target) |
|---|---|
| Discover agents automatically | Detect 100% of agents registered via SDK/log ingestion within 60s |
| Reduce MTTR for agent failures | Root-cause simulated failure in <2 min via dashboard |
| Cost visibility | Show cost breakdown by agent/model/task with <5% variance from actual API billing |
| Duplicate detection | Flag agents with >85% functional similarity |
| Security enforcement | Block and alert on out-of-scope data access in real time |
| Audit trail | 100% of agent actions logged with input/output/model/timestamp, queryable |

---

## 5. Scope

### 5.1 In Scope (MVP — Phase 1)
1. **Agent Registry & Discovery**
   - SDK/middleware wrapper (Python) that any agent (LangGraph, CrewAI, OpenAI Agents SDK, custom) imports to auto-register itself, its model, tools, and each invocation.
   - Manual registration API for agents that can't use the SDK.
2. **Dependency Graph**
   - Live graph: Agent → Model → Tools/APIs → Data sources.
   - Visualized as an interactive node graph.
3. **Observability Dashboard**
   - Per-agent: call volume, latency, error/hallucination-flag rate, cost, last-active timestamp.
   - Timeline/event view per agent (like a trace viewer).
4. **Cost Engine**
   - Token usage × model pricing table → real-time cost per agent/task/team.
   - Recommendation: "80% of this agent's calls could use a cheaper model."
5. **Similarity/Duplicate Detection**
   - Embed agent descriptions + tool/prompt signatures → cosine similarity → flag duplicates.
6. **Security Scope Enforcement**
   - Declarative policy per agent (allowed data sources/tools).
   - Middleware blocks and logs out-of-policy calls in real time.
7. **Audit Log**
   - Immutable, queryable log of every agent action (who, what, when, model, inputs/outputs redacted per policy).

### 5.2 Out of Scope (Future Phases)
- Building/orchestrating agents itself
- Digital-twin simulation of agent behavior before deployment
- Computer-vision UI-change detection for browser agents
- Automatic model routing across GPT/Claude/Gemini/etc.
- Marketplace for agents/plugins
- On-prem/air-gapped enterprise deployment, SOC2/HIPAA certification

*(These map to your Phase 2/3 roadmap — listed in Section 10.)*

---

## 6. User Stories

- As a platform lead, I want a single dashboard listing every registered agent, so I know what exists.
- As an engineer, I want to click an agent and see its dependency graph, so I understand what it touches.
- As a manager, I want an alert when an agent's error rate spikes, so I can react before it causes damage.
- As a FinOps analyst, I want cost broken down by agent and model, so I can find savings.
- As a security lead, I want to define what data an agent may access, and be alerted the moment it tries to go outside that scope.
- As a developer, I want to search "refund agent" before building one, so I don't duplicate existing work.
- As a compliance officer, I want to export a full audit trail for any agent's decisions over a date range.

---

## 7. System Architecture (MVP)

```
┌─────────────────────────────────────────────────────────┐
│                     Agent Genome Web App                 │
│        (Next.js + React + TypeScript + Tailwind)          │
└───────────────┬─────────────────────────────┬────────────┘
                │ REST/GraphQL API             │ WebSocket (live events)
┌───────────────▼─────────────────────────────▼────────────┐
│                    Backend API (FastAPI)                  │
│  - Registry service   - Policy engine   - Cost engine      │
│  - Similarity engine  - Audit service   - Alerting service │
└───────┬───────────────────┬───────────────────┬───────────┘
        │                   │                   │
┌───────▼──────┐   ┌────────▼────────┐   ┌──────▼───────┐
│ Postgres      │   │ Graph DB (Neo4j │   │ Vector DB     │
│ (registry,    │   │ or Memgraph)    │   │ (Qdrant) for  │
│ audit log,    │   │ agent/tool/data │   │ similarity     │
│ policies,     │   │ dependency graph│   │ search         │
│ cost records) │   └─────────────────┘   └───────────────┘
└───────────────┘

        ▲
        │ events (agent calls, tool calls, model calls)
┌───────┴───────────────────────────────────────────────────┐
│         Agent Genome SDK (Python pip package)              │
│  Drop into any agent codebase:                             │
│  from agent_genome import track                            │
│  @track(agent="refund-agent", policy="finance-scope")      │
│  def handle_request(...): ...                              │
└──────────────────────────────────────────────────────────┘
```

### Data Model (core entities)
- **Agent**: id, name, owner, description, framework, models_used, tools_used, policy_id, created_at
- **Event**: id, agent_id, timestamp, model, tokens_in/out, cost, latency_ms, tool_calls[], data_accessed[], status, flagged_reason
- **Policy**: id, agent_id, allowed_data_sources[], allowed_tools[], allowed_models[]
- **Tool/DataSource**: id, name, type, sensitivity_level
- **AuditRecord**: event_id, redacted_input, redacted_output, decision, approver (if human-in-loop)

---

## 8. Tech Stack (MVP — trimmed for buildability)

| Layer | Choice |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind, D3.js or React Flow (for graph viz) |
| Backend | Python, FastAPI |
| Relational DB | PostgreSQL |
| Graph DB | Neo4j (or Memgraph) |
| Vector DB | Qdrant |
| SDK | Python package (`pip install agent-genome-sdk`) |
| Auth | Clerk/Auth0 or simple JWT for MVP |
| Realtime | WebSockets (FastAPI + Socket.IO) |
| Deployment | Docker Compose (local/demo); Kubernetes manifests (stretch) |
| Monitoring (of the platform itself) | Prometheus + Grafana (optional for MVP) |

---

## 9. MVP Build Plan (suggested for Antigravity task breakdown)

**Milestone 1 — Core Registry (Week 1–2)**
- FastAPI backend + Postgres schema (Agent, Event, Policy tables)
- Python SDK: `@track` decorator that logs agent invocations to the API
- Basic Next.js dashboard: list of registered agents

**Milestone 2 — Dependency Graph (Week 3–4)**
- Neo4j integration; write graph edges on each event (Agent→Model, Agent→Tool, Agent→DataSource)
- React Flow visualization of the live graph per agent

**Milestone 3 — Observability + Cost (Week 5–6)**
- Model pricing table; compute cost per event
- Per-agent dashboard: latency, cost, error rate, timeline/trace view
- Alerting: threshold-based (e.g., error rate > X% triggers Slack/webhook alert)

**Milestone 4 — Security Policies (Week 7–8)**
- Policy CRUD UI
- SDK enforcement: block calls outside declared scope, log violation
- Real-time violation alert in dashboard

**Milestone 5 — Similarity Detection (Week 9)**
- Embed agent descriptions/prompts (OpenAI/Claude embeddings) into Qdrant
- "Similar agents" panel on each agent's page

**Milestone 6 — Audit Trail & Polish (Week 10–12)**
- Immutable audit log with export (CSV/PDF)
- Public demo dataset + seed script simulating 20–50 fake agents for demo purposes
- README, architecture docs, deployment guide (for open-source positioning)

---

## 10. Roadmap Beyond MVP (Phase 2/3)

- Digital-twin simulation: dry-run an agent's workflow before production deployment
- Automatic multi-model routing (cost/latency/quality-based)
- Computer-vision UI-diffing for browser/RPA agents (detect UI changes that break automations)
- Agent marketplace / plugin ecosystem
- On-prem/enterprise packaging, SSO, compliance certifications
- "Shadow AI" discovery (detect unregistered agents via network/API traffic analysis)

---

## 11. Risks & Open Questions

- **Instrumentation adoption risk**: value depends on agents actually using the SDK. Mitigation: also support log-based ingestion (agents ship logs to a generic ingestion endpoint) so adoption doesn't require code changes everywhere.
- **Similarity detection accuracy**: cosine similarity on descriptions is a weak proxy for "does the same job." Consider also comparing tool/API signatures.
- **Cost accuracy**: requires an up-to-date, per-provider pricing table that needs maintenance as prices change.
- **Scope creep**: the original brainstorm includes an enormous surface area (vision, multi-agent hierarchies, marketplace). This PRD intentionally cuts to a demoable MVP; keep Phase 2/3 items out of the initial build.

---

## 12. Why This Project Is Differentiated (for your own pitch/interviews)

Elevator pitch: *"Agent Genome discovers every AI agent in an organization, maps what they touch, monitors their health and cost, enforces security boundaries, and gives compliance teams an audit trail — the observability layer the AI-agent era needs, the way Datadog became the observability layer for cloud infrastructure."*

This project demonstrates: agent instrumentation/SDK design, graph databases, vector similarity search, cost/FinOps engineering, policy/security enforcement, and audit-log systems — a rarer combination than a typical chatbot or RAG project.
