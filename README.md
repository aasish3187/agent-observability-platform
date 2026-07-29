# Agent Genome: Enterprise AI Observability Platform

![Agent Genome Hero](https://via.placeholder.com/1200x400?text=Agent+Genome+-+Enterprise+Observability)

**Agent Genome** is a production-grade observability platform and control plane engineered specifically for modern organizations deploying fleets of autonomous AI agents. 

As enterprises transition from single LLM integrations (like basic chatbots) to complex, multi-agent workflows (utilizing frameworks like LangChain, AutoGen, CrewAI, and Hugging Face), traditional application monitoring tools fall short. Agent Genome fills this gap by providing unprecedented, real-time visibility into agent actions, security policies, and token costs.

---

## 🎯 The Problem It Solves

When an AI agent is given autonomy to use tools, query databases, or call external APIs, you need to know exactly what it is doing. 
- **Cost Blowouts**: A rogue agent stuck in a loop can consume thousands of dollars in LLM API credits in minutes.
- **Security Risks**: An agent might attempt to access a production database or send PII to an unauthorized external API.
- **Debugging Nightmares**: When a multi-agent workflow fails, finding exactly which agent failed and why is incredibly difficult without specialized tracing.

**Agent Genome solves this by acting as a central nervous system for your AI fleet.**

---

## 🚀 Core Features & Deep Dive

### 1. Real-Time Telemetry & Activity Feed
Agent Genome doesn't just log data; it streams it. The platform uses WebSockets to push agent invocations, tool usage, and LLM completions directly to your screen with sub-second latency. You can watch your agents "think" and act in real-time on the global dashboard.

### 2. Dynamic Cost Analytics (The Ledger)
Different models cost different amounts. Agent Genome's Backend Cost Engine automatically intercepts the `model_name` and token counts from your agents, cross-references them against active pricing tiers (e.g., GPT-4 vs Claude 3.5 Sonnet vs Llama 3), and aggregates the exact dollar amount spent. You can view costs per agent, per model, or across the entire fleet over custom timeframes.

### 3. Active Security & Policy Enforcement
Agent Genome is not just passive monitoring; it is an active control plane. You can define custom security policies via the UI:
*   *Example 1: "Block any agent from calling the `delete_user` tool."*
*   *Example 2: "Audit (Log) any external API calls made to `api.thirdparty.com`."*

The backend's Policy Engine evaluates every incoming agent action against these rules in real-time. If an action violates a `Block` policy, the backend will halt the action and flag a critical security violation.

### 4. Cross-Framework Support
Whether your team is building agents in Python using LangChain, defining conversational agents in AutoGen, or deploying custom open-source models via Hugging Face, Agent Genome provides a unified SDK to track them all in one pane of glass.

---

## 🖥️ UI Walkthrough: Detailed Screen Explanations

The user interface was meticulously designed using a "Liquid Glass" aesthetic, featuring floating components, deep dark modes, and crisp typography to feel like a premium command center.

### 1. The Global Dashboard (The Command Center)
![Dashboard Screenshot](./screenshots/dashboard.png)
*   **KPI Metrics**: Instantly view the health of your fleet—Total Active Agents, 24-hour Total Cost, Average Latency, and Success Rates.
*   **Live Activity Timeline**: A scrolling, real-time feed of what your agents are doing right now.
*   **Cost & Usage Charts**: Visual representations of token spend and latency trends over time.

### 2. Agent Catalog (The Fleet)
![Agent Catalog Screenshot](./screenshots/catalog.png)
*   **Fleet Overview**: A beautiful grid view of every registered agent in your workspace.
*   **Status Badges**: Instantly see if an agent is `Healthy`, `Degraded`, or `Failed`.
*   **Technical Details**: Identifies the specific framework (e.g., LangGraph) and the underlying models (e.g., `claude-3.5-sonnet`) powering each agent.

### 3. Agent Details & Live Console (The Microscope)
![Agent Details Screenshot](./screenshots/agent-details.png)
*   **Suspend/Activate Switch**: A functional kill-switch. If an agent goes rogue, you can instantly suspend it.
*   **Live Console**: A terminal-like interface that streams the raw JSON payloads and execution logs of the specific agent, allowing engineers to debug the LLM's exact thought process.
*   **Agent-Specific Metrics**: Success rates, historical latency, and tool usage graphs isolated for a single agent.

### 4. Cost Analytics 
![Cost Analytics Screenshot](./screenshots/cost-analytics.png)
*   **Model Breakdown**: See exactly which foundation models are consuming your budget.
*   **Historical Trends**: Analyze cost trends over 7, 30, or 90 days to forecast your monthly infrastructure spend.

### 5. Security & Policies (The Guardrails)
![Security Policies Screenshot](./screenshots/security.png)
*   **Policy Manager**: Create, edit, and enforce rules across your fleet.
*   **Enforcement Actions**: Configure whether a policy violation should `Audit` (log it) or `Block` (halt execution).
*   **Violation Logs**: A detailed audit trail of every unauthorized action attempted by an agent.

---

## 🏗️ System Architecture & Data Flow

Agent Genome is built using a modern, highly scalable architecture.

1. **Ingestion (SDK)**: An agent performs an action. The Agent Genome SDK intercepts this action and sends an asynchronous, lightweight telemetry payload to the `POST /api/v1/events` endpoint.
2. **Policy Evaluation (FastAPI)**: The FastAPI backend intercepts the payload. The `policy_engine.py` evaluates the action against the active security rules in memory.
3. **Cost Calculation**: The `cost_engine.py` calculates the exact transaction cost based on token usage and model pricing.
4. **Database Storage (PostgreSQL)**: The event, its calculated cost, and any policy violations are committed asynchronously to the PostgreSQL database using SQLAlchemy.
5. **WebSocket Broadcast**: The backend immediately pushes the new event through an active WebSocket connection.
6. **UI Render (React)**: The Vite/React frontend receives the event, smoothly animating it into the Live Timeline and updating KPI counters instantly without a page refresh.

---

## 🛠️ Step-by-Step Installation Guide

Follow these exact steps to get Agent Genome running on your local machine.

### Prerequisites
- Node.js (v18 or higher)
- Python (v3.10 or higher)
- PostgreSQL (Installed locally or via Docker)

### Step 1: Database Setup
1. Open your PostgreSQL terminal (or pgAdmin) and create a new database:
   ```sql
   CREATE DATABASE agent_genome;
   ```
2. In the root of the project, create a `.env` file based on the example provided:
   ```env
   DATABASE_URL=postgresql+asyncpg://<YOUR_POSTGRES_USER>:<YOUR_PASSWORD>@localhost:5432/agent_genome
   SECRET_KEY=your-super-secret-key
   ALGORITHM=HS256
   ```

### Step 2: Backend Setup
Open a terminal in the project root directory.

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```
2. **Activate the virtual environment:**
   * On Windows: `venv\Scripts\activate`
   * On macOS/Linux: `source venv/bin/activate`
3. **Install dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```
4. **Seed the database (Run migrations & add mock data):**
   ```bash
   python -m backend.seed.seed_data
   ```
5. **Start the FastAPI server:**
   ```bash
   python -m uvicorn backend.main:app --reload
   ```
   *The backend is now running on http://localhost:8000*

### Step 3: Frontend Setup
Open a **new** terminal window and navigate to the frontend directory.

1. **Navigate to the frontend folder:**
   ```bash
   cd frontend
   ```
2. **Install Node dependencies:**
   ```bash
   npm install
   ```
3. **Start the development server:**
   ```bash
   npm run dev
   ```
   *The UI is now running. Check the terminal for the exact localhost port (usually http://localhost:5173).*

### Step 4: Run the Live Traffic Simulator
To truly experience the real-time capabilities of the dashboard, you can simulate a fleet of active agents. 

Open a **third** terminal window, ensure your Python virtual environment is activated, and run:
```bash
python backend/seed/simulate_traffic.py
```
*Navigate to your frontend UI and watch the dashboard light up with live agent activity!*

---
*Agent Genome — Securing and observing the autonomous workforce of the future.*
