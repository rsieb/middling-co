# Telegram Bot Current Issues - Baseline

**Branch**: `feature/fix-telegram-bot-reliability`
**Date**: 2025-11-26
**Status**: Technical debt documentation before refactor

## Critical Issues

### 1. Zero User Visibility During Agent Discussions
**Symptom**: User sends scenario → gets acknowledgment → radio silence → eventual completion (maybe)

**Root cause**: Message handler not working
- `register_reply()` callback defined but never called by AutoGen
- Debug logs show handler is never invoked
- Agent messages appear in logs but not in Telegram

**Impact**:
- User has no idea if agents are working or crashed
- No transparency into agent reasoning
- Can't tell if system is stuck or progressing

**Test case needed**:
```python
def test_agent_messages_sent_to_user_in_realtime():
    # Given a scenario is running
    # When agents exchange messages
    # Then user receives each message within 1 second
```

### 2. Scenarios Never Complete Reliably
**Symptom**: Agents discuss, hit max_round limit, then silence

**Root causes**:
1. Agents don't say TERMINATE (despite instructions)
2. Even when they do, termination handler may not fire
3. `scenario_running` flag never resets
4. User permanently blocked from new scenarios

**Evidence from logs**:
```
Bob (to chat_manager): Great plan, Roland!
Charlie (to chat_manager): Thanks, Roland! Your plan is solid...
[Repeats for 12 rounds]
[Silence - no completion message]
```

**Test cases needed**:
```python
def test_scenario_completes_when_agents_reach_consensus():
    # Agents should TERMINATE when they agree

def test_scenario_flag_resets_on_completion():
    # Flag must reset to allow new scenarios

def test_max_round_triggers_graceful_completion():
    # Don't just stop - notify user and reset
```

### 3. Zombie Threads from Previous Scenarios
**Symptom**: Old scenarios keep running after bot restart, interfering with new ones

**Root cause**:
- Daemon threads don't die when `pkill -f telegram_bot.py`
- No thread cleanup mechanism
- `active_chat["current_thread"]` tracked but not used

**Impact**:
- Old agents responding hours after their scenario "ended"
- Confusing messages mixing old and new scenarios
- Resource leak

**Test cases needed**:
```python
def test_scenario_thread_terminates_on_completion():
    # Thread should exit cleanly

def test_only_one_scenario_runs_at_a_time():
    # No overlapping scenario threads
```

### 4. Network Resilience Issues
**Symptom**: Bot loses connection on laptop sleep/wake or network change

**Evidence**:
```
httpcore.ConnectError: [Errno 8] nodename nor servname provided
telegram.error.NetworkError: httpx.ConnectError
[Repeated 100+ times]
```

**Root cause**:
- No retry logic for Telegram API calls
- Event loop reference becomes stale
- Bot doesn't detect and recover from network changes

**Test cases needed**:
```python
def test_bot_recovers_from_network_interruption():
    # Simulate network loss and recovery

def test_message_sending_retries_on_failure():
    # Don't spam errors, retry gracefully
```

### 5. Complex Async/Thread Coordination
**Symptom**: Hard to reason about code, hard to debug

**Architecture**:
```
Main Thread (Telegram async loop)
  └─> Scenario Thread (daemon, AutoGen sync calls)
       └─> Tries to send messages back to async loop
            via asyncio.run_coroutine_threadsafe()
```

**Problems**:
- Event loop captured during `post_init()`
- Can become stale if bot restarts
- Hard to test
- Race conditions possible

**Better approach**:
- Synchronous execution (blocking is fine for demo)
- OR proper async/await throughout
- NOT mixing sync threads + async loops

## Non-Critical Issues

### 6. No Test Coverage for Bot Logic
**Current coverage**: 0% for `scenarios/telegram_bot.py`

**Missing tests**:
- Scenario locking/unlocking
- Message acknowledgment generation
- Priority handling logic
- Cancel command
- Human input coordination

### 7. Agent Behavior Issues
**Symptom**: Agents agree with each other instead of asking Roland questions

**Evidence**: "Great plan, Roland!" when Roland only asked a question

**Root cause**:
- Alice presents question correctly: "Roland just asked us..."
- But agents still respond as if he answered
- Possible prompt engineering issue with AutoGen 0.2.35

### 8. Timeout Notification Useless
**Symptom**: 10-minute timeout warns user but doesn't fix anything

**Current behavior**:
```
⏱️ Timeout
Agents are taking longer than expected...
Send /cancel to stop
```

**Problem**: Thread keeps running, user still blocked

**Better**: Auto-cancel after timeout and notify

## Technical Debt

### Code Quality
- No separation of concerns (bot logic mixed with agent logic)
- Global `active_chat` dict instead of proper state management
- No error boundaries or recovery strategies
- Debugging via print statements instead of proper logging

### Dependencies
- AutoGen 0.2.35 (older version, API differences from 0.3+)
- `flaml.automl` warning on every start (harmless but annoying)

### Documentation
- No architecture diagrams
- No setup guide for contributors
- No troubleshooting playbook

## Success Criteria for Fix

### Must Have
1. ✅ User sees every agent message in real-time
2. ✅ Scenarios complete reliably (either TERMINATE or max_round)
3. ✅ User can start new scenarios immediately after completion
4. ✅ No zombie threads from previous scenarios
5. ✅ 80%+ test coverage for bot logic

### Should Have
1. ✅ Network errors handled gracefully with retry
2. ✅ Clear error messages with recovery instructions
3. ✅ Simplified architecture (sync OR async, not both)
4. ✅ Proper logging instead of print statements

### Nice to Have
1. Agent conversations actually useful (not just agreeing)
2. Progress indicators during long discussions
3. Ability to interrupt running scenarios
4. Persistent conversation history

## Proposed Solution Path

### Phase 1: Make It Work (This Branch)
1. Document issues (this file) ✅
2. Write failing tests for critical issues
3. Implement simplest solution that passes tests
4. Verify user experience improved

### Phase 2: Make It Right (Follow-up)
1. Refactor to clean architecture
2. Separate concerns (bot / agents / orchestration)
3. Add proper error handling
4. Improve agent prompts

### Phase 3: Make It Fast (Future)
1. Optimize LLM calls
2. Add caching where appropriate
3. Parallel agent execution where safe

## Next Steps

1. Write tests for critical issues (1-5)
2. Start with simplest fix: synchronous execution
3. Get real-time visibility working
4. Add proper completion and cleanup logic
5. Validate with end-to-end test
