# FastAPI + SQLModel Migration Plan

This document outlines the migration from loose scripts to a proper FastAPI application.

**Philosophy**: Every decision is already made. Just follow the steps.

---

## Target Structure

```
middling-co/
├── pyproject.toml           # Single config file (deps, tools, metadata)
├── .env                     # Secrets (API keys) - never commit
├── .env.example             # Template for .env
├── src/
│   └── middling/
│       ├── __init__.py
│       ├── main.py          # FastAPI app entry point
│       ├── config.py        # Settings via pydantic-settings
│       ├── db.py            # Database connection
│       ├── models/          # SQLModel database models
│       │   ├── __init__.py
│       │   ├── conversation.py
│       │   └── metrics.py
│       ├── agents/          # AutoGen integration
│       │   ├── __init__.py
│       │   ├── config.py    # LLM config (from team_config.py)
│       │   ├── team.py      # Agent definitions
│       │   └── scenarios.py # Predefined scenarios
│       ├── routes/          # API endpoints
│       │   ├── __init__.py
│       │   ├── agents.py    # /agents/* endpoints
│       │   ├── webhooks.py  # /webhooks/* endpoints
│       │   └── health.py    # /health endpoint
│       └── tracking/        # From bullspin tracker
│           ├── __init__.py
│           └── links.py
├── notebooks/               # Jupyter notebooks (moved)
│   └── bullspin_mvp.ipynb
├── tests/
│   └── test_api.py
└── README.md
```

---

## Step 1: Create pyproject.toml

Replace all `requirements.txt` files with one `pyproject.toml`:

```toml
[project]
name = "middling"
version = "0.1.0"
description = "AI-native company operations"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.32.0",
    "sqlmodel>=0.0.22",
    "pydantic-settings>=2.6.0",
    "pyautogen>=0.2.0",
    "python-dotenv>=1.0.0",
    "openai>=1.0.0",
    "httpx>=0.27.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "ruff>=0.8.0",
]

[project.scripts]
middling = "middling.main:cli"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/middling"]

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
```

---

## Step 2: Configuration (config.py)

One settings class. No choices to make.

```python
# src/middling/config.py
from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    # LLM Provider
    model_provider: Literal["openai", "openrouter", "anthropic"] = "openai"
    default_model: str = "gpt-4o-mini"

    # API Keys (loaded from .env)
    openai_api_key: str | None = None
    openrouter_api_key: str | None = None
    anthropic_api_key: str | None = None

    # Database
    database_url: str = "sqlite:///./middling.db"

    # App
    debug: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
```

---

## Step 3: Database Setup (db.py)

SQLite by default. No external database needed.

```python
# src/middling/db.py
from sqlmodel import SQLModel, create_engine, Session
from middling.config import settings

engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    connect_args={"check_same_thread": False}  # SQLite specific
)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
```

---

## Step 4: Models (models/)

```python
# src/middling/models/conversation.py
from sqlmodel import SQLModel, Field
from datetime import datetime
import json

class ConversationLog(SQLModel, table=True):
    __tablename__ = "conversation_logs"

    id: int | None = Field(default=None, primary_key=True)
    scenario_name: str
    scenario_text: str
    messages: str  # JSON string
    agent_count: int
    turn_count: int
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def get_messages(self) -> list[dict]:
        return json.loads(self.messages)

    def set_messages(self, messages: list[dict]):
        self.messages = json.dumps(messages)
```

```python
# src/middling/models/metrics.py
from sqlmodel import SQLModel, Field
from datetime import datetime

class AgentRun(SQLModel, table=True):
    __tablename__ = "agent_runs"

    id: int | None = Field(default=None, primary_key=True)
    scenario: str
    status: str  # "started", "completed", "failed"
    duration_seconds: float | None = None
    token_count: int | None = None
    error_message: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

```python
# src/middling/models/__init__.py
from .conversation import ConversationLog
from .metrics import AgentRun

__all__ = ["ConversationLog", "AgentRun"]
```

---

## Step 5: FastAPI App (main.py)

```python
# src/middling/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from middling.db import init_db
from middling.routes import agents, webhooks, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables
    init_db()
    yield
    # Shutdown: nothing needed

app = FastAPI(
    title="Middling Company API",
    description="AI-native company operations",
    version="0.1.0",
    lifespan=lifespan,
)

# Register routes
app.include_router(health.router, tags=["health"])
app.include_router(agents.router, prefix="/agents", tags=["agents"])
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])

# CLI entry point
def cli():
    import uvicorn
    uvicorn.run("middling.main:app", host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    cli()
```

---

## Step 6: Routes

```python
# src/middling/routes/health.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health():
    return {"status": "ok"}
```

```python
# src/middling/routes/agents.py
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlmodel import Session
from pydantic import BaseModel
from middling.db import get_session
from middling.models import AgentRun
from middling.agents.scenarios import SCENARIOS
from middling.agents.team import run_scenario_task

router = APIRouter()

class RunScenarioRequest(BaseModel):
    scenario: str | None = None
    custom: str | None = None

@router.get("/scenarios")
async def list_scenarios():
    """List available predefined scenarios."""
    return {"scenarios": list(SCENARIOS.keys())}

@router.post("/run")
async def run_scenario(
    request: RunScenarioRequest,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
):
    """Trigger an agent scenario (runs in background)."""
    if request.custom:
        scenario_text = request.custom
        scenario_name = "custom"
    elif request.scenario:
        if request.scenario not in SCENARIOS:
            raise HTTPException(400, f"Unknown scenario: {request.scenario}")
        scenario_text = SCENARIOS[request.scenario]
        scenario_name = request.scenario
    else:
        raise HTTPException(400, "Provide 'scenario' or 'custom'")

    # Log the run
    run = AgentRun(scenario=scenario_name, status="started")
    session.add(run)
    session.commit()
    session.refresh(run)

    # Execute in background
    background_tasks.add_task(run_scenario_task, run.id, scenario_name, scenario_text)

    return {"run_id": run.id, "status": "started"}

@router.get("/runs/{run_id}")
async def get_run(run_id: int, session: Session = Depends(get_session)):
    """Get status of an agent run."""
    run = session.get(AgentRun, run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    return run
```

```python
# src/middling/routes/webhooks.py
from fastapi import APIRouter, Request, BackgroundTasks

router = APIRouter()

@router.post("/github")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    """Handle GitHub webhook events."""
    payload = await request.json()
    event = request.headers.get("X-GitHub-Event", "unknown")

    # TODO: Implement event routing based on labels
    # For now, just acknowledge
    return {"received": event, "action": payload.get("action")}
```

```python
# src/middling/routes/__init__.py
from . import agents, webhooks, health
```

---

## Step 7: Migrate AutoGen Code

```python
# src/middling/agents/config.py
from middling.config import settings

def get_llm_config() -> dict:
    """Get LLM config based on provider setting."""
    provider = settings.model_provider
    model = settings.default_model

    if provider == "openrouter":
        return {
            "config_list": [{
                "model": model,
                "api_key": settings.openrouter_api_key,
                "base_url": "https://openrouter.ai/api/v1",
            }],
            "temperature": 0.7,
        }
    elif provider == "anthropic":
        return {
            "config_list": [{
                "model": model,
                "api_key": settings.anthropic_api_key,
                "api_type": "anthropic",
            }],
            "temperature": 0.7,
        }
    else:
        return {
            "config_list": [{
                "model": model,
                "api_key": settings.openai_api_key,
            }],
            "temperature": 0.7,
        }

LLM_CONFIG = get_llm_config()
```

```python
# src/middling/agents/team.py
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
from sqlmodel import Session
from middling.db import engine
from middling.models import AgentRun, ConversationLog
from middling.agents.config import LLM_CONFIG
import time
import json

# Agent definitions (same as before, just using imported LLM_CONFIG)
AGENTS = {
    "alice": {
        "name": "Alice",
        "system_message": """You are Alice, an early employee at Middling Company.
Your background: Product sense, coding (Python/JS), customer support, data analysis.
Your style: Jump in where needed, ask clarifying questions, take ownership.""",
    },
    "bob": {
        "name": "Bob",
        "system_message": """You are Bob, an early employee at Middling Company.
Your background: Marketing, growth, content, design, operations, metrics.
Your style: Creative, experimental, think about user perception and growth.""",
    },
    "charlie": {
        "name": "Charlie",
        "system_message": """You are Charlie, an early employee at Middling Company.
Your background: Customer success, operations, documentation, process design.
Your style: Customer-focused, detail-oriented, good at follow-through.""",
    },
}

def create_agents():
    """Create the agent team."""
    agents = []
    for config in AGENTS.values():
        agent = AssistantAgent(
            name=config["name"],
            system_message=config["system_message"],
            llm_config=LLM_CONFIG,
        )
        agents.append(agent)

    founder = UserProxyAgent(
        name="Founder",
        system_message="You are the Founder. Set direction, make final decisions, trust your team.",
        human_input_mode="NEVER",  # Fully autonomous for API use
        code_execution_config=False,
    )
    agents.append(founder)
    return agents

def run_scenario_task(run_id: int, scenario_name: str, scenario_text: str):
    """Background task to run agent scenario."""
    start_time = time.time()

    with Session(engine) as session:
        run = session.get(AgentRun, run_id)

        try:
            agents = create_agents()
            groupchat = GroupChat(agents=agents, messages=[], max_round=50)
            manager = GroupChatManager(groupchat=groupchat)

            founder = agents[-1]
            founder.initiate_chat(manager, message=scenario_text)

            # Save conversation
            log = ConversationLog(
                scenario_name=scenario_name,
                scenario_text=scenario_text,
                messages=json.dumps(groupchat.messages),
                agent_count=len(agents),
                turn_count=len(groupchat.messages),
            )
            session.add(log)

            # Update run status
            run.status = "completed"
            run.duration_seconds = time.time() - start_time

        except Exception as e:
            run.status = "failed"
            run.error_message = str(e)
            run.duration_seconds = time.time() - start_time

        session.commit()
```

```python
# src/middling/agents/scenarios.py
SCENARIOS = {
    "crisis": """URGENT: A customer just tweeted that our app lost their data.
We need to investigate, respond publicly, fix the bug, reach out directly, and update monitoring.
Who's taking what? Let's move fast but not break things further.""",

    "opportunity": """Someone on Reddit posted asking for exactly what we're building.
How should we respond? Direct reply? What messaging? Offer early access?
Is this a marketing opportunity or just help one person?""",

    "planning": """2 weeks until launch. Core works, 10 feature requests, 3 bugs, no blog post,
marketing site needs copy, no analytics yet. What do we build vs cut?""",

    "operations": """Monday pile-up: 5 support tickets, blog due Friday, file upload bug,
hosting bill 3x, competitor launched similar feature. How do we prioritize?""",

    "strategy": """1 month live: 500 signups, 150 active, 20% WoW growth, $0 revenue.
Feedback: need mobile (15x), confused onboarding (8x), want integrations (12x).
What do we focus on next month?""",
}
```

---

## Step 8: .env.example

```bash
# LLM Configuration
MODEL_PROVIDER=openai
DEFAULT_MODEL=gpt-4o-mini

# API Keys (provide one based on MODEL_PROVIDER)
OPENAI_API_KEY=
OPENROUTER_API_KEY=
ANTHROPIC_API_KEY=

# Database (SQLite default, no config needed)
# DATABASE_URL=sqlite:///./middling.db

# App
DEBUG=false
```

---

## Installation & Running

```bash
# Install in development mode
pip install -e ".[dev]"

# Copy and edit environment
cp .env.example .env
# Edit .env with your API key

# Run the server
middling
# Or: uvicorn middling.main:app --reload

# Test it
curl http://localhost:8000/health
curl http://localhost:8000/agents/scenarios
curl -X POST http://localhost:8000/agents/run -H "Content-Type: application/json" -d '{"scenario": "crisis"}'
```

---

## Migration Checklist

- [ ] Create `pyproject.toml`
- [ ] Create `src/middling/` directory structure
- [ ] Create `config.py` with Settings class
- [ ] Create `db.py` with SQLite setup
- [ ] Create models (`conversation.py`, `metrics.py`)
- [ ] Create `main.py` with FastAPI app
- [ ] Create routes (`health.py`, `agents.py`, `webhooks.py`)
- [ ] Migrate `team_config.py` → `agents/config.py` + `agents/team.py`
- [ ] Migrate `run_scenario.py` → `agents/scenarios.py`
- [ ] Move `tracker/` → `tracking/`
- [ ] Move notebooks to `notebooks/`
- [ ] Delete old `autogen-agents/` and `bullspin-detector/agentic/` directories
- [ ] Update `.env.example`
- [ ] Test: `pip install -e .` and `middling`

---

## What You Get

After migration:

| Before | After |
|--------|-------|
| `python run_scenario.py --scenario crisis` | `curl -X POST localhost:8000/agents/run -d '{"scenario":"crisis"}'` |
| Conversations lost after run | Persisted in SQLite |
| No metrics | Every run tracked with duration, status |
| Manual execution only | API-triggered, GitHub Actions ready |
| Scattered files | Standard src-layout |

**Database location**: `./middling.db` (SQLite file, auto-created)

**API docs**: http://localhost:8000/docs (auto-generated Swagger UI)
