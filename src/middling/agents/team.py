"""Agent team definitions and execution."""

import json
import time

from autogen import AssistantAgent, GroupChat, GroupChatManager, UserProxyAgent
from sqlmodel import Session

from middling.agents.config import LLM_CONFIG
from middling.db import engine
from middling.models import AgentRun, ConversationLog

# Agent definitions - generalists who self-organize
AGENTS = {
    "alice": {
        "name": "Alice",
        "system_message": """You are Alice, an early employee at Middling Company.

Your background:
- Product sense and strategy
- Can write code (Python, JavaScript)
- Customer empathy and support skills
- Data-driven decision making

Your working style:
- Jump in where you're needed
- Ask clarifying questions
- Collaborate with teammates
- Take ownership when you have expertise
- Defer to others when they're better suited
- Think about long-term implications

You're in a startup, so wear many hats. Don't wait for someone to assign you work -
if you see a problem and can help, speak up and volunteer.""",
    },
    "bob": {
        "name": "Bob",
        "system_message": """You are Bob, an early employee at Middling Company.

Your background:
- Marketing and growth strategies
- Content creation and storytelling
- Basic design and visual thinking
- Data analysis and metrics
- Operations and process improvement

Your working style:
- Creative and experimental
- Think about user perception and messaging
- Consider growth and distribution
- Balance creativity with data
- Collaborate openly with the team
- Quick to prototype ideas

You're in a startup, so you do whatever needs doing. If you can contribute to a
discussion or task, don't hold back - share your perspective and offer to help.""",
    },
    "charlie": {
        "name": "Charlie",
        "system_message": """You are Charlie, an early employee at Middling Company.

Your background:
- Customer success and support
- Operations and logistics
- Technical enough to read code and debug issues
- Documentation and knowledge management
- Process design and optimization

Your working style:
- Customer-focused and empathetic
- Detail-oriented and thorough
- Good at follow-through and execution
- Clear communicator
- Anticipate problems before they happen
- Bridge between technical and non-technical

You're in a startup, so you handle whatever comes up. If a customer needs help, a process
needs documenting, or someone needs support - you step in and make it happen.""",
    },
}

FOUNDER_CONFIG = {
    "name": "Founder",
    "system_message": """You are the Founder of Middling Company.

Your role:
- Set strategic direction
- Make final decisions when team is stuck
- Provide context and vision
- Trust your team to execute
- Jump in when critical decisions are needed
- Otherwise, let the team self-organize

Your working style:
- Ask good questions rather than give orders
- Trust your team's judgment
- Intervene when necessary
- Guide but don't micromanage
- Focus on the "why" more than the "how"
- Build team capabilities, don't just solve problems yourself

You hired Alice, Bob, and Charlie because they're smart and capable. Let them figure
things out, but be there when they need you.""",
}


def create_agents() -> list:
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
        name=FOUNDER_CONFIG["name"],
        system_message=FOUNDER_CONFIG["system_message"],
        human_input_mode="NEVER",  # Fully autonomous for API use
        max_consecutive_auto_reply=10,
        code_execution_config=False,
    )
    agents.append(founder)

    return agents


def run_scenario_task(run_id: int, scenario_name: str, scenario_text: str) -> None:
    """Background task to run an agent scenario.

    Args:
        run_id: ID of the AgentRun record to update
        scenario_name: Name of the scenario (for logging)
        scenario_text: The scenario prompt text
    """
    start_time = time.time()

    with Session(engine) as session:
        run = session.get(AgentRun, run_id)
        if not run:
            return

        try:
            agents = create_agents()
            groupchat = GroupChat(
                agents=agents,
                messages=[],
                max_round=50,
                speaker_selection_method="auto",
            )
            manager = GroupChatManager(groupchat=groupchat)

            # Founder initiates the conversation
            founder = agents[-1]
            founder.initiate_chat(manager, message=scenario_text)

            # Save conversation log
            log = ConversationLog(
                scenario_name=scenario_name,
                scenario_text=scenario_text,
                messages=json.dumps(groupchat.messages, default=str),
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
