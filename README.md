# Agent Genome: Enterprise AI Observability Platform

![Agent Genome Hero](https://via.placeholder.com/1200x400?text=Agent+Genome+-+Enterprise+Observability)

**Agent Genome** is a production-grade observability platform and control plane engineered for modern organizations deploying fleets of autonomous AI agents. 

As enterprises transition from single LLM integrations to complex, multi-agent workflows (utilizing frameworks like LangChain, AutoGen, CrewAI, and Hugging Face), traditional monitoring tools fall short. Agent Genome fills this gap by providing unprecedented, real-time visibility into agent actions, security, and costs.

---

## 🚀 Core Features & Capabilities

Agent Genome isn't just a dashboard; it's an active control plane that intercepts, evaluates, and monitors agent traffic. 

1. **Real-Time Telemetry & Activity Feed**: Watch your agents execute tasks live. The platform uses WebSockets to stream agent invocations, tool usage, and LLM completions directly to your screen with sub-second latency.
2. **Dynamic Cost Analytics**: Automatically calculates and aggregates API spend (tokens in/out) across your entire fleet. Break down costs by specific models (GPT-4, Claude 3.5 Sonnet, Llama 3) or by individual agents.
3. **Active Security & Policy Enforcement**: A robust backend policy engine evaluates every agent action in real-time. You can define custom rules (e.g., "No external API calls to unauthorized domains" or "Block access to Production DB") and the engine will immediately flag and halt unauthorized access.
4. **Automated Alerting**: Set automated thresholds for latency spikes, error rates, and security policy violations.
5. **Cross-Framework Support**: Natively built to track and manage agents across diverse ecosystems including OpenAI, Anthropic, Hugging Face, LangChain, and CrewAI.

---

## 🖥️ UI Walkthrough: What Is What

I've designed the UI with a premium "Liquid Glass" aesthetic—featuring frosted glass panels, perfectly balanced dark/light modes, and a highly tactile floating layout. 

### 1. The Global Dashboard (The Command Center)
![Dashboard Screenshot](./screenshots/dashboard.png)
*   **KPI Cards**: At the top, you'll see your critical metrics: Total active agents, 24-hour total cost, average latency, and success rates.
*   **Live Activity Timeline**: A real-time, scrolling feed of exactly what your agents are doing right now. You can see which tools they are invoking (e.g., Jira API, PostgreSQL Database) and whether those invocations succeeded or failed.
*   **Cost & Usage Charts**: Visual representations of your token spend over time.

### 2. Agent Catalog (The Fleet)
![Agent Catalog Screenshot](./screenshots/catalog.png)
*   **Fleet Overview**: A grid view of every registered agent in your workspace.
*   **Status Badges**: Instantly see if an agent is `Healthy`, `Degraded`, or `Failed`.
*   **Technical Details**: Displays the specific framework (e.g., LangGraph) and the underlying models (e.g., `claude-3.5-sonnet`) the agent is powered by.

### 3. Agent Details & Live Console (The Microscope)
![Agent Details Screenshot](./screenshots/agent-details.png)
*   **Suspend/Activate**: A functional kill-switch. If an agent goes rogue or consumes too much budget, you can instantly suspend it from this screen.
*   **Live Console**: A terminal-like interface that streams the raw JSON payloads and execution logs of the specific agent, allowing for deep debugging of LLM thought processes.
*   **Agent-Specific Metrics**: Success rates, historical latency, and specific tool usage graphs isolated for a single agent.

### 4. Cost Analytics (The Ledger)
![Cost Analytics Screenshot](./screenshots/cost-analytics.png)
*   **Model Breakdown**: See exactly which foundation models are eating up your budget. 
*   **Historical Trends**: Analyze cost trends over 7, 30, or 90 days to forecast your monthly AI infrastructure spend.

### 5. Security & Policies (The Guardrails)
![Security Policies Screenshot](./screenshots/security.png)
*   **Policy Manager**: Create and enforce rules across your fleet.
*   **Enforcement Actions**: Configure whether a policy violation should just `Audit` (log it) or `Block` (halt the agent's execution).
*   **Violation Logs**: A detailed audit trail of every time an agent attempted an unauthorized action.

---

## 🏗️ Architecture & How It Works

Agent Genome is built using a modern, scalable architecture designed for high throughput.

### The Flow of Data
1. **Agent SDK / Ingestion**: An agent (running anywhere in your infrastructure) performs an action and sends a lightweight telemetry payload to the `POST /api/v1/events` endpoint.
2. **Policy Evaluation**: The FastAPI backend intercepts the payload. The `policy_engine.py` evaluates the action against the workspace's active security rules in memory.
3. **Cost Calculation**: The `cost_engine.py` looks at the token usage and the model name, multiplying it by the current pricing tiers to calculate the exact transaction cost.
4. **Database Storage**: The event, its cost, and any policy violations are committed asynchronously to the PostgreSQL database.
5. **WebSocket Broadcast**: The backend immediately pushes the new event through an active WebSocket connection to the React frontend.
6. **UI Update**: The frontend receives the event, smoothly animating it into the Live Timeline and updating the KPI counters instantly.

---

## 🛠️ Tech Stack

**Backend**
*   **FastAPI (Python 3.10+)**: High-performance asynchronous API.
*   **PostgreSQL & SQLAlchemy**: Relational database for persistent audit trails and configuration.
*   **Pydantic**: Strict data validation for incoming telemetry.
*   **WebSockets**: For real-time UI updates.

**Frontend**
*   **React 18 & Vite**: Lightning-fast frontend build tooling.
*   **Tailwind CSS**: Custom "Liquid Glass" design system with deep dark mode and crisp light mode support.
*   **Recharts**: For dynamic cost and latency visualization.

---

## 🏁 Getting Started

### 1. Database & Backend Setup
```bash
# Set up virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r backend/requirements.txt

# Create a local Postgres database named 'agent_genome'
# Then seed the database with mock configurations
python -m backend.seed.seed_data

# Start the API server
python -m uvicorn backend.main:app --reload
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 3. Run the Live Simulator (Optional)
To see the dashboard come alive without hooking up real agents, run the traffic simulator in a separate terminal:
```bash
python backend/seed/simulate_traffic.py
```

---
*Developed as an enterprise-grade solution for the next generation of autonomous AI systems.*
