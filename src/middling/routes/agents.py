"""Agent-related API endpoints."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from middling.agents.scenarios import SCENARIOS
from middling.agents.team import run_scenario_task
from middling.db import get_session
from middling.models import AgentRun, ConversationLog

router = APIRouter()


class RunScenarioRequest(BaseModel):
    """Request body for running a scenario."""

    scenario: str | None = None
    custom: str | None = None


class RunScenarioResponse(BaseModel):
    """Response for a started scenario run."""

    run_id: int
    status: str


@router.get("/scenarios")
async def list_scenarios() -> dict:
    """List available predefined scenarios."""
    return {
        "scenarios": {
            name: text[:100] + "..." if len(text) > 100 else text
            for name, text in SCENARIOS.items()
        }
    }


@router.post("/run", response_model=RunScenarioResponse)
async def run_scenario(
    request: RunScenarioRequest,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
) -> RunScenarioResponse:
    """Trigger an agent scenario (runs in background).

    Provide either a predefined scenario name or custom scenario text.
    """
    if request.custom:
        scenario_text = request.custom
        scenario_name = "custom"
    elif request.scenario:
        if request.scenario not in SCENARIOS:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown scenario: {request.scenario}. "
                f"Available: {list(SCENARIOS.keys())}",
            )
        scenario_text = SCENARIOS[request.scenario]
        scenario_name = request.scenario
    else:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'scenario' (predefined) or 'custom' (text)",
        )

    # Create run record
    run = AgentRun(scenario=scenario_name, status="started")
    session.add(run)
    session.commit()
    session.refresh(run)

    # Execute in background
    background_tasks.add_task(run_scenario_task, run.id, scenario_name, scenario_text)

    return RunScenarioResponse(run_id=run.id, status="started")


@router.get("/runs")
async def list_runs(
    limit: int = 20,
    session: Session = Depends(get_session),
) -> list[AgentRun]:
    """List recent agent runs."""
    statement = select(AgentRun).order_by(AgentRun.created_at.desc()).limit(limit)
    runs = session.exec(statement).all()
    return list(runs)


@router.get("/runs/{run_id}")
async def get_run(
    run_id: int,
    session: Session = Depends(get_session),
) -> AgentRun:
    """Get status of an agent run."""
    run = session.get(AgentRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.get("/conversations")
async def list_conversations(
    limit: int = 20,
    session: Session = Depends(get_session),
) -> list[dict]:
    """List recent conversation logs (without full messages)."""
    statement = (
        select(ConversationLog).order_by(ConversationLog.created_at.desc()).limit(limit)
    )
    logs = session.exec(statement).all()
    return [
        {
            "id": log.id,
            "scenario_name": log.scenario_name,
            "agent_count": log.agent_count,
            "turn_count": log.turn_count,
            "created_at": log.created_at,
        }
        for log in logs
    ]


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: int,
    session: Session = Depends(get_session),
) -> dict:
    """Get a full conversation log with messages."""
    log = session.get(ConversationLog, conversation_id)
    if not log:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {
        "id": log.id,
        "scenario_name": log.scenario_name,
        "scenario_text": log.scenario_text,
        "messages": log.get_messages(),
        "agent_count": log.agent_count,
        "turn_count": log.turn_count,
        "created_at": log.created_at,
    }
