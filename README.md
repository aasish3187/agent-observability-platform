# Agent Genome

**Enterprise Autonomous Agent Observability Platform**

Agent Genome is a modern, real-time observability platform designed for fleets of autonomous AI agents. As organizations move from single LLM calls to complex, multi-agent systems (using frameworks like LangChain, Autogen, CrewAI, and Hugging Face models), traditional monitoring falls short. 

Agent Genome provides unprecedented visibility into what your agents are doing, how much they cost, and whether they are violating security policies—in real-time.

---

## 🚀 Key Features

*   **Real-time Activity Feed**: Watch your agents execute tasks live with a WebSocket-powered activity stream.
*   **Cost Analytics**: Track API spend (tokens in/out) aggregated across your entire fleet, broken down by model (GPT-4, Claude, Llama 3, etc.).
*   **Security & Policy Engine**: Define custom data access policies. The backend automatically evaluates every agent action and blocks unauthorized access to sensitive systems (like PII or Production Databases).
*   **Alerting System**: Automated threshold alerts for latency spikes, error rates, and policy violations.
*   **Hugging Face Integration**: Natively supports deploying and tracking open-source models hosted on Hugging Face.

## 🛠 Tech Stack

**Backend**
*   **Framework**: FastAPI (Python 3)
*   **Database**: PostgreSQL
*   **ORM**: SQLAlchemy & Pydantic
*   **Real-time**: WebSockets (with simulated Redis pub/sub)

**Frontend**
*   **Framework**: React 18 + Vite
*   **Styling**: Tailwind CSS (with Glassmorphism aesthetic)
*   **Routing**: React Router DOM v6
*   **Icons**: Google Material Symbols

---

## 🏁 Getting Started

### Prerequisites
- Node.js (v18+)
- Python (v3.10+)
- PostgreSQL (Local or Docker)

### 1. Database Setup

1. Create a PostgreSQL database named `agent_genome`.
2. Copy the example `.env` (or create one in `backend/`):
   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/agent_genome
   SECRET_KEY=your-super-secret-key
   ALGORITHM=HS256
   ```

### 2. Backend Setup

```bash
# Navigate to the project root
cd GENOME

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Run the database migrations & seed the database with mock data
python -m backend.seed.seed_data

# Start the FastAPI server (Runs on port 8000)
python -m uvicorn backend.main:app --reload
```

### 3. Frontend Setup

In a new terminal window:

```bash
# Navigate to the frontend directory
cd GENOME/frontend

# Install dependencies
npm install

# Start the Vite development server (Runs on port 5173)
npm run dev
```

### 4. Running the Live Traffic Simulator (Optional)

To see the real-time WebSocket dashboard in action, you can run the traffic simulator. This script continuously generates mock agent invocations and pushes them to the backend API.

```bash
# From the project root with the virtual environment activated:
python backend/seed/simulate_traffic.py
```

---

## 🔐 Default Login Credentials

If you ran the `seed_data.py` script, a default admin account is created for you:

*   **Email**: `admin@acme.com`
*   **Password**: `admin123`

---

## 📖 Architecture Overview

The system is designed around a fast, asynchronous event ingestion API (`POST /api/v1/events`). 

1. **Ingestion**: Agents (or their wrappers) send execution payloads to the API.
2. **Policy Evaluation**: The `policy_engine.py` evaluates the payload against the workspace's security rules.
3. **Cost Engine**: The `cost_engine.py` calculates the exact dollar cost of the transaction based on the model used and tokens consumed.
4. **Broadcast**: The event is broadcasted via WebSockets to all connected clients in the workspace.
5. **Alerts**: If thresholds are crossed (e.g., too many errors), the `alert_service.py` fires an alert and broadcasts it to the UI.
