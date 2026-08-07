# Agent Genome - Enterprise AI Observability and Control Platform

<p align="center">
  <a href="./REPORT.md"><img src="https://img.shields.io/badge/Detailed_Report-Read_Now-FF6600?style=for-the-badge" alt="Detailed Report" /></a>
  <a href="https://ten-teams-hide.loca.lt"><img src="https://img.shields.io/badge/Live_Demo-LocalTunnel-000?style=for-the-badge&logo=vercel" alt="Live Demo" /></a>
  <a href="https://github.com/aasish3187/agent-observability-platform"><img src="https://img.shields.io/badge/Source_Code-GitHub-181717?style=for-the-badge" alt="Source Code" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React_18-61DAFB?style=flat-square&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Neo4j-4581C3?style=flat-square&logo=neo4j&logoColor=white" alt="Neo4j" />
  <img src="https://img.shields.io/badge/Qdrant-FF6B6B?style=flat-square&logo=qdrant&logoColor=white" alt="Qdrant" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/WebSocket-010101?style=flat-square&logo=socketdotio&logoColor=white" alt="WebSocket" />
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy" />
  <img src="https://img.shields.io/badge/Sentence_Transformers-FFCA28?style=flat-square&logo=huggingface&logoColor=black" alt="Sentence Transformers" />
</p>

<p align="center">
  <img src="https://img.shields.io/github/license/aasish3187/agent-observability-platform?style=flat-square&color=blue" alt="License" />
  <img src="https://img.shields.io/github/stars/aasish3187/agent-observability-platform?style=flat-square&color=yellow" alt="Stars" />
  <img src="https://img.shields.io/github/forks/aasish3187/agent-observability-platform?style=flat-square&color=green" alt="Forks" />
  <img src="https://img.shields.io/github/issues/aasish3187/agent-observability-platform?style=flat-square&color=red" alt="Issues" />
  <img src="https://img.shields.io/github/last-commit/aasish3187/agent-observability-platform?style=flat-square&color=purple" alt="Last Commit" />
  <img src="https://img.shields.io/github/repo-size/aasish3187/agent-observability-platform?style=flat-square&color=orange" alt="Repo Size" />
</p>

---

**Agent Genome** is a production-grade observability platform and control plane engineered specifically for modern organizations deploying fleets of autonomous AI agents. It provides unprecedented, real-time visibility into agent actions, security policies, and token costs across diverse LLM frameworks like LangChain, CrewAI, AutoGen, and Hugging Face.

> Built by **Aasish** | Vignan University  
> **[Live Demo](https://ten-teams-hide.loca.lt)** | **[Report Bug](https://github.com/aasish3187/agent-observability-platform/issues)** | **[Request Feature](https://github.com/aasish3187/agent-observability-platform/issues/new)**

---

## About Agent Genome

As enterprises transition from single LLM integrations (like basic chatbots) to complex, multi-agent workflows, traditional application monitoring tools fall short. **Agent Genome** fills this gap by acting as a **central nervous system** for your AI fleet — providing real-time telemetry, cost tracking, security policy enforcement, and live latency metrics all in one pane of glass.

---

## The Problem Statement

When an AI agent is given autonomy to use tools, query databases, or call external APIs, you need to know exactly what it is doing:

1. **Cost Blowouts**: A rogue agent stuck in a loop can consume thousands of dollars in LLM API credits in minutes.
2. **Security Risks**: An agent might attempt to access a production database or send PII to an unauthorized external API.
3. **Debugging Nightmares**: When a multi-agent workflow fails, finding exactly which agent failed and why is incredibly difficult without specialized tracing.
4. **Compliance Gaps**: Enterprises need an auditable trail of every autonomous action taken by an AI agent for regulatory compliance.
5. **Framework Fragmentation**: Teams using different agent frameworks (LangChain, CrewAI, AutoGen) have no unified monitoring solution.

---

## How Agent Genome Solves Them

- **Real-Time Telemetry Stream**: Uses WebSockets to push agent invocations, tool usage, and LLM completions to your screen with sub-second latency. Watch your agents "think" in real-time.
- **Dynamic Cost Analytics**: Automatically intercepts `model_name` and token counts, cross-references them against active pricing tiers (GPT-4, Claude 3.5, Llama 3), and aggregates exact dollar amounts spent.
- **Active Security & Policy Enforcement**: Define custom security policies via the UI — block dangerous tool calls, audit external API access, or halt actions that violate compliance rules in real-time.
- **Cross-Framework Support**: A unified SDK tracks agents built in LangChain, AutoGen, CrewAI, or Hugging Face — all in one dashboard.
- **Graph-Based Agent Relationships**: Uses Neo4j to map and visualize agent-to-agent communication patterns and dependency chains.
- **Semantic Search**: Powered by Qdrant and Sentence Transformers for intelligent log search and pattern detection across agent traces.

---

## Screenshots

### The Global Dashboard (Command Center)
![Dashboard Screenshot](./screenshots/dashboard.png)
- **KPI Metrics**: Total Active Agents, 24-hour Total Cost, Average Latency, and Success Rates
- **Live Activity Timeline**: Real-time scrolling feed of agent actions
- **Cost & Usage Charts**: Token spend and latency trends over time

### Agent Catalog (The Fleet)
![Agent Catalog Screenshot](./screenshots/catalog.png)
- **Fleet Overview**: Grid view of every registered agent in your workspace
- **Status Badges**: Instant visibility into `Healthy`, `Degraded`, or `Failed` states
- **Technical Details**: Framework (LangGraph) and model (claude-3.5-sonnet) identification

### Agent Details & Live Console (The Microscope)
![Agent Details Screenshot](./screenshots/agent-details.png)
- **Suspend/Activate Switch**: Functional kill-switch for rogue agents
- **Live Console**: Terminal-like interface streaming raw JSON payloads and execution logs
- **Agent-Specific Metrics**: Isolated success rates, latency history, and tool usage

### Cost Analytics (The Ledger)
![Cost Analytics Screenshot](./screenshots/cost-analytics.png)
- **Model Breakdown**: Exact budget consumption per foundation model
- **Historical Trends**: Cost analysis over 7, 30, or 90-day windows for forecasting

### Security & Policies (The Guardrails)
![Security Policies Screenshot](./screenshots/security.png)
- **Policy Manager**: Create, edit, and enforce rules across your fleet
- **Enforcement Actions**: `Audit` (log it) or `Block` (halt execution) modes
- **Violation Logs**: Detailed audit trail of every unauthorized action

---

## System Architecture & Data Flow

Agent Genome is built using a modern, highly scalable microservices architecture:

```
┌─────────────┐    ┌──────────────────┐    ┌───────────────┐
│  AI Agents  │───▶│  FastAPI Backend  │───▶│  PostgreSQL   │
│  (SDK)      │    │  (Policy Engine)  │    │  (Events DB)  │
└─────────────┘    │  (Cost Engine)    │    └───────────────┘
                   │  (WebSocket Hub)  │    ┌───────────────┐
                   │                   │───▶│    Neo4j       │
                   └──────┬───────────┘    │  (Graph DB)   │
                          │                └───────────────┘
                          │                ┌───────────────┐
                          │───────────────▶│    Qdrant      │
                          │                │  (Vector DB)  │
                   ┌──────▼───────────┐    └───────────────┘
                   │  React Frontend  │
                   │  (Vite + Nginx)  │
                   └──────────────────┘
```

1. **Ingestion (SDK)**: Agent performs an action → SDK sends async telemetry to `POST /api/v1/events`
2. **Policy Evaluation**: `policy_engine.py` evaluates action against active security rules in memory
3. **Cost Calculation**: `cost_engine.py` calculates exact cost based on token usage and model pricing
4. **Multi-DB Storage**: Events → PostgreSQL, Agent Graphs → Neo4j, Embeddings → Qdrant
5. **WebSocket Broadcast**: Backend pushes events through active WebSocket connections
6. **UI Render**: React frontend animates events into the Live Timeline and updates KPIs instantly

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 18, Vite, Recharts | Interactive dashboard with real-time charts |
| **Backend** | FastAPI, Uvicorn, SQLAlchemy | High-performance async API server |
| **Primary DB** | PostgreSQL 15 | Relational storage for events, agents, policies |
| **Graph DB** | Neo4j 5 Community | Agent relationship mapping and dependency chains |
| **Vector DB** | Qdrant | Semantic search over agent traces and logs |
| **ML/NLP** | Sentence Transformers | Embedding generation for intelligent log search |
| **Auth** | JWT (python-jose), bcrypt | Secure token-based authentication |
| **Infra** | Docker Compose, Nginx | Containerized microservices deployment |
| **Real-Time** | WebSockets (Socket.IO) | Live telemetry streaming |

---

## Quick Start (Docker)

The fastest way to get Agent Genome running:

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### One-Command Deploy

```bash
# Clone the repository
git clone https://github.com/aasish3187/agent-observability-platform.git
cd agent-observability-platform

# Start all services (PostgreSQL, Neo4j, Qdrant, Backend, Frontend)
docker compose up -d --build
```

The platform will be available at **http://localhost:3000**

---

## Manual Setup (Development)

### Prerequisites
- Node.js (v22 or higher)
- Python (v3.11 or higher)
- PostgreSQL, Neo4j, Qdrant (or use Docker for databases)

### Step 1: Database Setup

```sql
CREATE DATABASE agent_genome;
```

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+asyncpg://<USER>:<PASSWORD>@localhost:5432/agent_genome
SECRET_KEY=your-super-secret-key
ALGORITHM=HS256
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-neo4j-password
QDRANT_HOST=localhost
QDRANT_PORT=6333
```

### Step 2: Backend Setup

```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r backend/requirements.txt

# Seed the database
python -m backend.seed.seed_data

# Start the FastAPI server
python -m uvicorn backend.main:app --reload
```

### Step 3: Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Step 4: Run Live Traffic Simulator

```bash
python backend/seed/simulate_traffic.py
```

Navigate to **http://localhost:5173** and watch the dashboard light up with live agent activity.

---

## Project Structure

```
agent-observability-platform/
├── backend/
│   ├── api/              # FastAPI route handlers
│   ├── core/             # Security, config, exceptions
│   ├── integrations/     # Neo4j, Qdrant clients
│   ├── models/           # SQLAlchemy ORM models
│   ├── schemas/          # Pydantic validation schemas
│   ├── services/         # Business logic (cost, alerts, policies)
│   ├── seed/             # Database seeding & traffic simulation
│   └── main.py           # Application entry point
├── frontend/
│   ├── src/
│   │   ├── components/   # React UI components
│   │   ├── pages/        # Dashboard, Catalog, Analytics pages
│   │   ├── lib/          # API client, WebSocket, utilities
│   │   └── App.jsx       # Root application component
│   └── Dockerfile        # Multi-stage build (Node → Nginx)
├── docker-compose.yml    # Full-stack orchestration
└── README.md
```

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## License

Distributed under the MIT License. See `LICENSE` for more information.

---

<p align="center">
  <b>Agent Genome</b> — Securing and observing the autonomous workforce of the future.
</p>
