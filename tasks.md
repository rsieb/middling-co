# Middling Company - Development Tasks

**Last Updated**: 2025-11-26
**Current Branch**: `feature/fix-telegram-bot-reliability`
**Main Branch**: `main` (up to date with TDD infrastructure)

## Context

Building AI-native virtual startup with proper engineering practices. Originally rushed for Copenhagen lecture (Nov 28), but pivoted to building it right with TDD after deprioritizing the demo (only 15 attendees).

**Key Decision**: Build robust foundation with tests, not rush to broken demo.

## Current State

### ✅ Completed
1. **TDD Infrastructure Setup**
   - pytest installed with coverage, async support, mocking
   - Test directory structure created (`agents/tests`, `scenarios/tests`, `tests/e2e`)
   - 13 passing tests for agent configuration (86% coverage)
   - pytest.ini configured with proper settings

2. **Agent Termination Logic**
   - TERMINATE instructions added to Alice, Bob, Charlie system messages
   - GroupChatManager configured to detect TERMINATE signal
   - `/cancel` command for stuck scenarios
   - Team-like priority handling ("is this more urgent?")

3. **Documentation**
   - `docs/development-approach.md` - TDD principles and rebuild plan
   - `docs/telegram-bot-issues.md` - Comprehensive issue baseline with test requirements
   - Success criteria defined

### 🔄 In Progress (Branch: feature/fix-telegram-bot-reliability)
None - ready to start next task

### 📋 Upcoming Tasks

## Phase 1: Fix Critical Telegram Bot Issues (TDD Approach)

### Task 1: Real-Time Message Visibility
**Priority**: CRITICAL
**Branch**: `feature/fix-telegram-bot-reliability`
**Estimated Time**: 2-3 hours

**Steps**:
1. Write failing test: `test_agent_messages_sent_to_telegram_realtime()`
   - File: `scenarios/tests/test_telegram_bot.py`
   - Test that when agents speak, user receives message within 1 second
   - Use mocks for Telegram API

2. Run test → verify it fails (RED)

3. Implement fix (GREEN):
   - Option A: Fix `register_reply()` callback issue
   - Option B: Different message interception approach
   - Option C: Simplify to synchronous execution with direct sends

4. Refactor if needed while keeping tests green

5. Verify user experience manually in Telegram

**Success Criteria**:
- Test passes
- Real Telegram messages appear during agent discussion
- Messages arrive in order
- No message loss

**Files to Modify**:
- `scenarios/telegram_bot.py` - message handler
- `scenarios/tests/test_telegram_bot.py` - new test file

---

### Task 2: Reliable Scenario Completion
**Priority**: CRITICAL
**Depends on**: Task 1 (or can be parallel)
**Estimated Time**: 2-3 hours

**Steps**:
1. Write failing tests:
   ```python
   def test_scenario_completes_when_agents_terminate()
   def test_scenario_flag_resets_on_completion()
   def test_max_round_triggers_graceful_completion()
   def test_completion_message_sent_to_user()
   ```

2. Run tests → verify failures (RED)

3. Implement fixes (GREEN):
   - Ensure TERMINATE is detected properly
   - Always reset `scenario_running` flag (try/finally)
   - Send clear completion message to user
   - Handle max_round gracefully (not just silence)

4. Refactor for clarity

**Success Criteria**:
- All tests pass
- Every scenario ends with clear completion message
- User can immediately start new scenario
- No scenarios hang indefinitely

**Files to Modify**:
- `scenarios/telegram_bot.py` - completion logic
- `scenarios/tests/test_telegram_bot.py` - tests

---

### Task 3: Eliminate Zombie Threads
**Priority**: HIGH
**Depends on**: Tasks 1 & 2
**Estimated Time**: 1-2 hours

**Steps**:
1. Write failing tests:
   ```python
   def test_only_one_scenario_thread_active()
   def test_scenario_thread_terminates_on_completion()
   def test_bot_restart_kills_all_threads()
   ```

2. Implement fix (GREEN):
   - **Option A**: Remove threading entirely (synchronous execution)
   - **Option B**: Proper thread lifecycle management with cleanup
   - **Recommended**: Option A for simplicity and testability

3. Verify no zombie threads after multiple scenario runs

**Success Criteria**:
- No threads running after scenario completion
- Clean restart leaves no orphaned threads
- Tests pass consistently

**Files to Modify**:
- `scenarios/telegram_bot.py` - threading logic

---

### Task 4: Network Resilience
**Priority**: MEDIUM
**Estimated Time**: 1-2 hours

**Steps**:
1. Write failing tests:
   ```python
   def test_telegram_send_retries_on_network_error()
   def test_bot_recovers_from_network_interruption()
   ```

2. Implement retry logic with exponential backoff

3. Add proper error logging (not just print statements)

**Success Criteria**:
- Transient network errors don't crash bot
- Messages eventually deliver after network recovery
- Clear error logs for debugging

**Files to Modify**:
- `scenarios/telegram_bot.py` - send_message function

---

## Phase 2: Improve Agent Behavior

### Task 5: Fix Agent Response Pattern
**Priority**: MEDIUM
**Estimated Time**: 2-3 hours

**Problem**: Agents say "Great plan, Roland!" when Roland only asked a question

**Steps**:
1. Write test for desired behavior:
   ```python
   def test_agents_discuss_without_assuming_roland_answered()
   def test_agents_ask_roland_questions_when_needed()
   ```

2. Investigate AutoGen 0.2.35 message injection

3. Adjust how scenario is presented to agents

4. Possibly improve agent system prompts

**Success Criteria**:
- Agents discuss amongst themselves properly
- Agents ask Roland strategic questions
- No "Thanks for your plan!" when no plan was provided

---

## Phase 3: Architecture Cleanup

### Task 6: Refactor to Clean Architecture
**Priority**: LOW (after functionality works)
**Estimated Time**: 3-4 hours

**Steps**:
1. Separate concerns:
   - `bot/telegram_handler.py` - Telegram API interaction
   - `orchestration/scenario_runner.py` - Agent coordination
   - `agents/team.py` - Agent creation and config

2. Remove global state (`active_chat` dict)

3. Proper dependency injection

4. Add logging framework (replace print statements)

**Success Criteria**:
- Each module has single responsibility
- Easy to test in isolation
- Clear interfaces between components

---

## Testing Strategy

### Test Levels
1. **Unit Tests** (Fast, isolated)
   - Agent configuration
   - Message formatting
   - State management logic
   - Mock external dependencies (Telegram API, LLM calls)

2. **Integration Tests** (Moderate speed)
   - Agent creation with real configs
   - GroupChat initialization
   - Message flow through system
   - Mock only external APIs

3. **End-to-End Tests** (Slow, full system)
   - Full scenario execution
   - Real Telegram bot (test account)
   - Mock only LLM responses (too expensive)

### Coverage Goals
- **Target**: 80% overall coverage
- **Critical paths**: 100% coverage (scenario completion, message sending)
- **Configuration**: 80%+ (already at 86%)

---

## Quick Start for Next Session

### Resume Development
```bash
# Check current state
git status
git log --oneline -5

# Ensure on feature branch
git checkout feature/fix-telegram-bot-reliability

# Run existing tests
pytest -v

# See what needs doing
cat tasks.md
```

### Start Task 1 (Real-Time Messages)
```bash
# Create test file
touch scenarios/tests/test_telegram_bot.py

# Write failing test (RED)
# ... write test_agent_messages_sent_to_telegram_realtime()

# Run to see failure
pytest scenarios/tests/test_telegram_bot.py -v

# Implement fix (GREEN)
# ... modify scenarios/telegram_bot.py

# Run to see pass
pytest scenarios/tests/test_telegram_bot.py -v

# Refactor if needed
# Keep tests green while improving code
```

---

## Branch Strategy

**main** - Stable, tested code only
- TDD infrastructure ✅
- Agent termination logic ✅
- Documentation ✅

**feature/fix-telegram-bot-reliability** - Current work
- Fix critical bot issues (Tasks 1-4)
- Merge to main when all tests pass

**Future branches**:
- `feature/improve-agent-behavior` (Task 5)
- `refactor/clean-architecture` (Task 6)

---

## Success Metrics

### Technical Health
- [ ] 80%+ test coverage
- [ ] All tests passing
- [ ] Zero flaky tests
- [ ] No zombie threads
- [ ] Clean error handling

### User Experience
- [ ] User sees all agent messages in real-time
- [ ] Scenarios complete reliably every time
- [ ] Clear feedback on what's happening
- [ ] Can run multiple scenarios sequentially
- [ ] Errors have recovery instructions

### Code Quality
- [ ] Separation of concerns
- [ ] Proper logging (not print statements)
- [ ] No global mutable state
- [ ] Easy to understand and modify
- [ ] Well-documented decisions

---

## Reference Documents

- `docs/development-approach.md` - Development philosophy and TDD principles
- `docs/telegram-bot-issues.md` - Detailed issue analysis and test requirements
- `pytest.ini` - Test configuration
- `requirements.txt` - Dependencies

---

## Known Issues to NOT Fix Yet

These are documented but deferred:

1. **flaml.automl warning** - Harmless, ignore for now
2. **AutoGen version** - 0.2.35 works, don't upgrade mid-feature
3. **No conversation history** - Add in Phase 4
4. **Agent prompts** - Improve in Phase 2 (Task 5)

---

## Contact/Context

**Project**: Middling Company - AI-native virtual startup
**Goal**: Demonstrate 10,000:1 users-per-employee ratio
**Current Phase**: Foundation with TDD
**Timeline**: No rush, build it right
**Copenhagen Lecture**: Deprioritized (15 attendees, using old slides)

Focus: Robust engineering over quick demos
