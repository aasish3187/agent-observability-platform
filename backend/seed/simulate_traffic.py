import asyncio
import logging
import os
import random
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# DEMO MODE GATE
# ---------------------------------------------------------------------------
DEMO_MODE = os.environ.get("DEMO_MODE", "false").lower() == "true"

if not DEMO_MODE:
    logger.error("Simulation script requires DEMO_MODE=true. Refusing to run in production.")
    exit(1)

logger.warning("⚠ DEMO MODE: Generating synthetic traffic. Do not use in production.")
# ---------------------------------------------------------------------------

import httpx

API_URL = "http://localhost:8000/api/v1"
EMAIL = "admin@acme.com"
PASSWORD = "admin123"

# Common models
MODELS = [
    "meta-llama/Meta-Llama-3-8B-Instruct",
    "gpt-4-turbo",
    "gpt-3.5-turbo",
    "Qwen/Qwen1.5-14B-Chat",
    "mistralai/Mistral-7B-Instruct-v0.2"
]

TOOLS = [
    [],
    [],
    [{"tool": "Public Search", "action": "search"}],
]

DATA_ACCESSED = [
    [],
    [],
    [{"source": "Public Web", "action": "scrape"}],
]

async def simulate_traffic():
    print("Starting Agent Genome Traffic Simulator...")
    
    async with httpx.AsyncClient() as client:
        # 1. Login to get token
        try:
            resp = await client.post(f"{API_URL}/auth/login", json={"email": EMAIL, "password": PASSWORD})
            resp.raise_for_status()
            token = resp.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print(f"[OK] Logged in successfully as {EMAIL}")
        except Exception as e:
            print(f"[ERROR] Failed to login. Is the backend running? {e}")
            return

        # 2. Get list of agents
        try:
            resp = await client.get(f"{API_URL}/agents", headers=headers)
            resp.raise_for_status()
            agents = resp.json().get("agents", [])
            print(f"[OK] Found {len(agents)} agents in the fleet.")
            if not agents:
                print("No agents found. Please run seed script first.")
                return
        except Exception as e:
            print(f"[ERROR] Failed to fetch agents: {e}")
            return

        print("\n[STARTED] Commencing live traffic generation. (Press Ctrl+C to stop)")
        
        # 3. Infinite loop generating traffic
        while True:
            agent = random.choice(agents)
            
            # Determine success or failure or blocked
            # mostly success (85%), some errors (10%), some blocked (5%)
            rand = random.random()
            if rand < 0.85:
                status = "success"
                error_msg = None
            elif rand < 0.95:
                status = "error"
                error_msg = random.choice(["Connection timeout", "Rate limit exceeded", "Model hallucination detected"])
            else:
                # We'll submit as success but let the backend policy engine block it if we access prohibited data
                status = "success"
                error_msg = None

            tokens_in = random.randint(50, 2000)
            tokens_out = random.randint(10, 800)
            
            event_payload = {
                "agent_id": agent["id"],
                "model": random.choice(agent.get("models_used") or MODELS),
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "latency_ms": random.randint(200, 3500),
                "tool_calls": random.choice(TOOLS),
                "data_accessed": random.choice(DATA_ACCESSED),
                "status": status,
                "error_message": error_msg
            }
            
            # Occasionally force a policy violation (e.g. accessing PII if they have strict policy)
            if random.random() < 0.05:
                event_payload["data_accessed"] = [{"source": "Customer PII", "action": "read"}]
            
            try:
                resp = await client.post(f"{API_URL}/events", json=event_payload, headers=headers)
                resp.raise_for_status()
                res_data = resp.json()
                final_status = res_data.get("status")
                print(f"[{time.strftime('%H:%M:%S')}] Event triggered -> Agent: {agent['name'][:15]:<15} | Status: {final_status:<8} | Latency: {event_payload['latency_ms']}ms")
            except Exception as e:
                print(f"Failed to post event: {e}")

            # Sleep randomly between 1 and 4 seconds
            await asyncio.sleep(random.uniform(1.0, 4.0))

if __name__ == "__main__":
    asyncio.run(simulate_traffic())
