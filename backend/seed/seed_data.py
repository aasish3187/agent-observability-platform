"""
Agent Genome — Seed Data Generator.
Generates realistic dummy data (Workspace, Admin, Policies, Agents, Events)
to populate the dashboard for demonstration purposes.
"""

import asyncio
import random
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.security import hash_password
from backend.database import async_session_factory
from backend.models.agent import Agent, AgentFramework, AgentStatus, DataClassification
from backend.models.alert import Alert, AlertSeverity, AlertStatus
from backend.models.cost import ModelPricing
from backend.models.event import Event, EventStatus
from backend.models.policy import Policy
from backend.models.user import Team, User, UserRole, Workspace
from backend.services.cost_engine import DEFAULT_MODEL_PRICING

# Realistic Agent Personas
AGENT_PERSONAS = [
    {"name": "Customer Support Bot", "framework": AgentFramework.langchain, "models": ["gpt-4o", "gpt-3.5-turbo"], "tools": ["Zendesk API", "Internal KB"], "ds": ["Support Tickets DB", "Confluence"], "class": DataClassification.internal},
    {"name": "Sales Lead Scraper", "framework": AgentFramework.crewai, "models": ["gpt-3.5-turbo"], "tools": ["LinkedIn Scraper", "Clearbit"], "ds": ["CRM DB"], "class": DataClassification.public},
    {"name": "Financial Report Generator", "framework": AgentFramework.autogen, "models": ["claude-3-opus", "gpt-4"], "tools": ["Calculator", "Bloomberg API"], "ds": ["ERP Database", "Payroll DB"], "class": DataClassification.confidential},
    {"name": "Code Review Assistant", "framework": AgentFramework.custom, "models": ["gpt-4-turbo"], "tools": ["GitHub API", "Linter"], "ds": ["Source Code Repo"], "class": DataClassification.internal},
    {"name": "HR Onboarding Agent", "framework": AgentFramework.langgraph, "models": ["claude-3.5-sonnet"], "tools": ["Workday API", "Email Sender"], "ds": ["Employee Directory"], "class": DataClassification.confidential},
    {"name": "Marketing Copywriter", "framework": AgentFramework.openai, "models": ["gpt-4o"], "tools": ["SEO Analyzer", "Grammarly API"], "ds": ["Campaign Assets"], "class": DataClassification.public},
    {"name": "Data Analyst Copilot", "framework": AgentFramework.langchain, "models": ["claude-3-opus"], "tools": ["SQL Executor", "Python REPL"], "ds": ["Data Warehouse", "Snowflake"], "class": DataClassification.restricted},
    {"name": "Legal Contract Reviewer", "framework": AgentFramework.custom, "models": ["gpt-4"], "tools": ["DocuSign API", "PDF Parser"], "ds": ["Contract Vault"], "class": DataClassification.restricted},
    {"name": "IT Helpdesk Automator", "framework": AgentFramework.crewai, "models": ["gemini-1.5-pro"], "tools": ["Jira API", "Active Directory"], "ds": ["IT Asset DB"], "class": DataClassification.internal},
    {"name": "Social Media Manager", "framework": AgentFramework.openai, "models": ["gpt-3.5-turbo", "gemini-1.5-flash"], "tools": ["Twitter API", "Buffer API"], "ds": ["Social Metrics DB"], "class": DataClassification.public},
    {"name": "HF Language Translator", "framework": AgentFramework.huggingface, "models": ["mistralai/Mistral-7B-Instruct-v0.2"], "tools": ["Wiki API"], "ds": ["Translation Memory"], "class": DataClassification.public},
    {"name": "HF Medical Q&A Bot", "framework": AgentFramework.huggingface, "models": ["meta-llama/Meta-Llama-3-8B-Instruct"], "tools": ["PubMed Search", "Medical Dictionary"], "ds": ["Knowledge Base"], "class": DataClassification.restricted},
    {"name": "HF Code Generator", "framework": AgentFramework.huggingface, "models": ["Qwen/Qwen1.5-14B-Chat"], "tools": ["GitHub API", "Linter"], "ds": ["Code Repositories"], "class": DataClassification.internal},
]


async def seed_database():
    """Wipe and re-seed the relational DB with realistic demo data."""
    print("Starting database seed process...")
    async with async_session_factory() as session:
        try:
            from sqlalchemy import text
            await session.execute(text("DROP SCHEMA public CASCADE"))
            await session.execute(text("CREATE SCHEMA public"))
            await session.execute(text("GRANT ALL ON SCHEMA public TO public"))
            await session.commit()
            
            # Recreate tables
            from backend.database import engine, Base
            from backend.models import agent, audit, cost, event, policy, tool, user
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            
            # 1. Base Setup (Pricing, Workspace, User)
            print("Seeding Pricing Table...")
            for pricing in DEFAULT_MODEL_PRICING:
                exists = (await session.execute(
                    select(ModelPricing).where(ModelPricing.model_name == pricing["model_name"])
                )).scalar_one_or_none()
                if not exists:
                    session.add(ModelPricing(**pricing))

            print("Seeding Workspace & Admin User...")
            ws = (await session.execute(select(Workspace).where(Workspace.url_slug == "acme-corp"))).scalar_one_or_none()
            if not ws:
                ws = Workspace(name="Acme Corp", url_slug="acme-corp", email_domain="acme.com")
                session.add(ws)
                await session.flush()

            admin = (await session.execute(select(User).where(User.email == "admin@acme.com"))).scalar_one_or_none()
            if not admin:
                admin = User(
                    email="admin@acme.com",
                    hashed_password=hash_password("admin123"),
                    full_name="Alice Admin",
                    role=UserRole.admin,
                    workspace_id=ws.id,
                )
                session.add(admin)
                await session.flush()
            
            eng_team = Team(name="Engineering", workspace_id=ws.id)
            sales_team = Team(name="Sales", workspace_id=ws.id)
            session.add_all([eng_team, sales_team])
            await session.flush()

            # 2. Policies
            print("Seeding Policies...")
            strict_policy = Policy(
                name="Strict Financial Policy",
                description="Only allows approved models and blocks external APIs.",
                workspace_id=ws.id,
                created_by=admin.id,
                allowed_data_sources=[{"name": "ERP Database", "access_level": "read"}, {"name": "Payroll DB", "access_level": "read"}],
                allowed_tools=[{"name": "Calculator"}],
                allowed_models=["gpt-4", "claude-3-opus"]
            )
            lenient_policy = Policy(
                name="Lenient Marketing Policy",
                description="Allows most public tools and cheaper models.",
                workspace_id=ws.id,
                created_by=admin.id,
                allowed_data_sources=[{"name": "CRM DB", "access_level": "read_write"}, {"name": "Campaign Assets", "access_level": "read"}],
                allowed_tools=[{"name": "Twitter API"}, {"name": "SEO Analyzer"}],
                allowed_models=["gpt-3.5-turbo", "gpt-4o", "gemini-1.5-flash"]
            )
            session.add_all([strict_policy, lenient_policy])
            await session.flush()

            # 3. Agents (Generate ~30 agents based on personas)
            print("Seeding Agents...")
            agents = []
            for i in range(30):
                persona = random.choice(AGENT_PERSONAS)
                policy = strict_policy if persona["class"] in [DataClassification.confidential, DataClassification.restricted] else lenient_policy
                
                agent = Agent(
                    name=f"{persona['name']} {i+1:02d}",
                    description=f"Automated agent for {persona['name'].lower()} tasks.",
                    owner_id=admin.id,
                    team_id=eng_team.id if i % 2 == 0 else sales_team.id,
                    framework=persona["framework"],
                    models_used=persona["models"],
                    tools_used=persona["tools"],
                    policy_id=policy.id if random.random() > 0.3 else None,  # 30% have no policy
                    status=random.choices([AgentStatus.healthy, AgentStatus.warning, AgentStatus.failed], weights=[0.8, 0.15, 0.05])[0],
                    data_classification=persona["class"],
                    workspace_id=ws.id,
                    created_at=datetime.now(timezone.utc) - timedelta(days=random.randint(10, 60)),
                )
                session.add(agent)
                agents.append((agent, persona))
            await session.flush()

            # 4. Events (Generate ~1000 events over the last 30 days)
            print("Seeding Events...")
            now = datetime.now(timezone.utc)
            
            for _ in range(1000):
                agent, persona = random.choice(agents)
                days_ago = random.uniform(0, 30)
                event_time = now - timedelta(days=days_ago)
                
                model = random.choice(persona["models"])
                is_error = random.random() < 0.05
                is_blocked = not is_error and random.random() < 0.08
                
                status = EventStatus.success
                error_msg = None
                flagged_reason = None
                
                if is_error:
                    status = EventStatus.error
                    error_msg = random.choice(["Connection timeout", "API Rate Limit Exceeded", "Invalid prompt format"])
                elif is_blocked:
                    status = EventStatus.blocked
                    flagged_reason = "Policy Violation: Unauthorized tool access"
                    
                tokens_in = random.randint(100, 4000)
                tokens_out = random.randint(50, 1500)
                latency = random.randint(500, 8000)
                
                # Mock cost computation logic
                cost = 0.0
                if status == EventStatus.success:
                    if "gpt-4" in model or "opus" in model:
                        cost = (tokens_in * 0.01 / 1000) + (tokens_out * 0.03 / 1000)
                    else:
                        cost = (tokens_in * 0.001 / 1000) + (tokens_out * 0.002 / 1000)
                
                event = Event(
                    agent_id=agent.id,
                    workspace_id=ws.id,
                    timestamp=event_time,
                    model=model,
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    latency_ms=latency,
                    cost=cost,
                    status=status,
                    error_message=error_msg,
                    flagged_reason=flagged_reason,
                    tool_calls=[{"tool": t, "action": "execute"} for t in random.sample(persona["tools"], k=min(len(persona["tools"]), random.randint(0, 2)))],
                    data_accessed=[{"source": ds, "action": "read"} for ds in random.sample(persona["ds"], k=min(len(persona["ds"]), random.randint(0, 2)))],
                )
                session.add(event)

            await session.commit()
            
            # 5. Alerts
            print("Seeding Alerts...")
            for _ in range(15):
                agent, persona = random.choice(agents)
                days_ago = random.uniform(0, 10)
                alert_time = now - timedelta(days=days_ago)
                
                alert_types = [
                    {"severity": AlertSeverity.critical, "msg": f"Policy violation: Unauthorized access to {random.choice(['Production DB', 'PII Database'])}"},
                    {"severity": AlertSeverity.warning, "msg": f"Latency spiked to {random.randint(4000, 8000)}ms"},
                    {"severity": AlertSeverity.warning, "msg": f"Error rate spiked to {random.uniform(5.0, 15.0):.1f}%"},
                    {"severity": AlertSeverity.info, "msg": f"Budget utilization at 80%"},
                ]
                
                alert_data = random.choice(alert_types)
                alert = Alert(
                    agent_id=agent.id,
                    workspace_id=ws.id,
                    severity=alert_data["severity"],
                    message=alert_data["msg"],
                    triggered_at=alert_time,
                    status=random.choice([AlertStatus.active, AlertStatus.acknowledged, AlertStatus.dismissed] if hasattr(AlertStatus, 'dismissed') else [AlertStatus.active, AlertStatus.resolved])
                )
                session.add(alert)

            await session.commit()
            print("Seed completed successfully!")
            print("Login with: admin@acme.com / admin123")
            
        except Exception as e:
            await session.rollback()
            print(f"Error during seed: {e}")


if __name__ == "__main__":
    asyncio.run(seed_database())
