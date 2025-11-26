# Middling Company - Development Approach

## Context Change (Nov 26, 2025)

**Original goal**: Rush to get Telegram bot demo working for Copenhagen lecture (Nov 28)
**New goal**: Build AI-native virtual startup properly with robust engineering practices

Lecture is deprioritized (only 15 attendees, using existing slides). We now have time to build this right.

## Core Development Principles

### 1. Test-Driven Development (TDD)
- **RED**: Write failing test first
- **GREEN**: Write minimal code to pass
- **REFACTOR**: Clean up while keeping tests green
- No production code without tests
- No skipping tests to "move faster"

### 2. Quality Gates
- All tests must pass before committing
- Code review before merging
- Type checking (where applicable)
- Linting standards enforced

### 3. Incremental Development
- Small, focused changes
- Commit frequently
- Feature branches for new work
- Clear rollback points

### 4. Documentation
- Code explains "how", comments explain "why"
- Architecture decisions documented (ADRs)
- Setup instructions kept current
- API contracts specified

## Current System Issues

### Telegram Bot Problems
1. **No test coverage** - entire bot is untested
2. **Threading complexity** - daemon threads, zombie scenarios, no cleanup
3. **Error handling** - generic try/catch, no specific recovery
4. **Visibility** - users get no feedback during agent discussions
5. **Termination logic** - agents don't reliably stop when done
6. **Network resilience** - breaks on network changes

### Technical Debt
1. **AutoGen 0.2.35** - older version with API differences
2. **Message handler** - `register_reply` not working as expected
3. **Event loop coordination** - complex async/thread interaction
4. **State management** - global `active_chat` dict, no persistence

## Rebuild Plan - TDD Approach

### Phase 1: Foundation with Tests
**Goal**: Solid, tested foundation before adding complexity

1. **Agent Configuration Tests**
   - Test agent creation with correct configs
   - Test LLM config loading from env
   - Test agent system messages

2. **Message Handling Tests**
   - Test scenario text parsing
   - Test acknowledgment generation
   - Test paraphrasing logic

3. **Scenario Management Tests**
   - Test scenario locking/unlocking
   - Test concurrent scenario prevention
   - Test cancellation logic

### Phase 2: Simplified Synchronous Version
**Goal**: Get it working reliably without threading complexity

1. **Synchronous scenario execution**
   - User sends scenario
   - Bot blocks until agents finish
   - User sees all agent messages
   - Clear completion signal

2. **Benefits**:
   - No threading bugs
   - No zombie scenarios
   - Predictable behavior
   - Easier to test

3. **Trade-off**:
   - User waits during discussion
   - But gets transparency and reliability

### Phase 3: Add Async ONLY When Needed
**Goal**: Add complexity incrementally, with tests

1. **Background processing**
   - Only if sync version proves too slow
   - With proper thread management
   - With progress updates
   - All tested

2. **Graceful degradation**
   - Fall back to sync on errors
   - Never leave user hanging

### Phase 4: Agent Improvements
**Goal**: Make agents actually useful

1. **Better termination**
   - Agents know when to stop
   - Clear consensus detection
   - Proper handoff to founder

2. **Strategic questions**
   - Agents ask Roland meaningful questions
   - Not just agreeing with each other

3. **Memory/context**
   - Agents remember previous discussions
   - Build on past decisions

## Testing Strategy

### Unit Tests
- Agent configuration loading
- Message formatting
- Scenario state management
- LLM config validation

### Integration Tests
- Agent creation with real configs
- GroupChat initialization
- Message flow through system
- Termination signal handling

### End-to-End Tests
- Full scenario execution
- User input simulation
- Message delivery verification
- Error recovery paths

### What NOT to Test
- External LLM API responses (mock these)
- Telegram API (mock these)
- Network reliability (assume it fails)

## Project Structure

```
middling-co/
├── agents/
│   ├── __init__.py
│   ├── team_config.py
│   └── tests/
│       ├── test_agent_creation.py
│       └── test_team_config.py
├── scenarios/
│   ├── __init__.py
│   ├── telegram_bot.py
│   └── tests/
│       ├── test_scenario_management.py
│       ├── test_message_handling.py
│       └── test_telegram_integration.py
├── tests/
│   ├── e2e/
│   │   └── test_full_scenario.py
│   └── fixtures/
│       └── mock_configs.py
└── docs/
    ├── development-approach.md (this file)
    ├── architecture-decisions/
    └── setup-guide.md
```

## Next Steps

1. **Set up testing infrastructure**
   - Install pytest
   - Configure test runner
   - Set up coverage reporting

2. **Write first test (TDD)**
   - Test: Agent creation loads correct config
   - Make it fail (RED)
   - Implement minimum to pass (GREEN)
   - Refactor

3. **Incrementally add tests**
   - One feature at a time
   - Always RED → GREEN → REFACTOR

4. **Document as we go**
   - Why certain decisions were made
   - What alternatives were considered
   - Trade-offs accepted

## Success Metrics

### Technical
- [ ] 80%+ test coverage
- [ ] All tests passing
- [ ] Zero flaky tests
- [ ] Clean type checking (if applicable)
- [ ] No linting errors

### Functional
- [ ] Users always know what's happening
- [ ] Scenarios complete reliably
- [ ] Errors have clear recovery paths
- [ ] Can run multiple scenarios in sequence
- [ ] Agents produce useful output

### Operational
- [ ] Easy to run locally
- [ ] Simple deployment process
- [ ] Clear error messages
- [ ] Observable system state
- [ ] Recoverable from failures

## Anti-Patterns to Avoid

1. ❌ "Let's just make it work, we'll test later"
2. ❌ "This is too simple to test"
3. ❌ "We don't have time for tests"
4. ❌ "Let me just add this one feature..."
5. ❌ "Tests are slowing me down"

## Mindset Shift

**Before**: Rush to demo → fragile system → debugging hell
**After**: Build foundation → add features → reliable system

We're building infrastructure for an AI-native company. It needs to be solid.
