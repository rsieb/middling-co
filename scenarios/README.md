# Scenarios

Run conversational agent scenarios to test coordination and observe emergent behavior.

## Quick Start

```bash
# Activate virtual environment
source .venv/bin/activate

# Run a predefined scenario
python scenarios/run_scenario.py --scenario crisis
python scenarios/run_scenario.py --scenario opportunity
python scenarios/run_scenario.py --scenario planning

# Custom scenario
python scenarios/run_scenario.py --custom "Your scenario text here"
```

## Available Scenarios

- **crisis**: Customer data loss emergency response
- **opportunity**: Reddit marketing opportunity discussion
- **planning**: Pre-launch prioritization decisions
- **operations**: Monday morning pile-up coordination
- **strategy**: 1-month retrospective and pivots
- **launch**: Bullspin Detector launch strategy and positioning

## How It Works

1. **Founder** (UserProxyAgent) kicks off with scenario description
2. **Alice, Bob, Charlie** (generalist agents) self-organize and coordinate
3. Conversation runs until `max_round` limit or agents say "TERMINATE"
4. Output saved to `/logs/` for analysis

## Configuration

- Agent definitions: `/agents/team_config.py`
- Environment variables: `.env` in project root
- Cost controls: MODEL_PROVIDER and DEFAULT_MODEL in `.env`

## Observing Results

Conversations appear live in terminal and are saved to `/logs/`.

See `/learnings/` for documented observations and patterns.
