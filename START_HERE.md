# 👋 Start Here

## Quick Resume (30 seconds)

**Where we are**:
- Branch: `feature/fix-telegram-bot-reliability`
- Tests: 13 passing ✅
- Next: Write failing tests for real-time message visibility

**What to do**:
```bash
git checkout feature/fix-telegram-bot-reliability
cat tasks.md  # Full task list
```

---

## Full Context (5 minutes)

### 📋 Read These Files In Order

1. **SESSION_SUMMARY.md** - What happened last session (5 min read)
2. **tasks.md** - What to do next (10 min read)
3. **docs/telegram-bot-issues.md** - What's broken and why (15 min read)
4. **docs/development-approach.md** - How we work (TDD principles)

### 🎯 Current Goal

Fix Telegram bot reliability issues using Test-Driven Development:
- Write failing test (RED)
- Implement minimal fix (GREEN)
- Refactor while keeping tests green

### ✅ What's Done

- TDD infrastructure (pytest, coverage, async support)
- 13 tests for agent configuration (all passing)
- Agent TERMINATE signal logic
- Comprehensive documentation
- Clean git workflow

### 🔨 What's Next

**Task 1**: Real-time message visibility
- File: `scenarios/tests/test_telegram_bot.py` (create)
- Test: Agent messages appear in Telegram within 1 second
- Fix: Make message handler actually work

**Task 2**: Reliable scenario completion
**Task 3**: Eliminate zombie threads
**Task 4**: Network resilience

See `tasks.md` for full breakdown.

---

## Running Tests

```bash
# All tests
pytest -v

# Just agent config tests (13 passing)
pytest agents/tests -v

# With coverage report
pytest --cov

# Watch mode (install pytest-watch first)
ptw
```

---

## Project Structure

```
middling-co/
├── agents/
│   ├── team_config.py          # Agent configs (86% tested)
│   └── tests/
│       └── test_team_config.py # 13 passing tests ✅
├── scenarios/
│   ├── telegram_bot.py         # Needs fixes (0% tested)
│   └── tests/
│       └── (empty - Task 1)    # Write tests here
├── docs/
│   ├── development-approach.md # TDD principles
│   └── telegram-bot-issues.md  # Issue baseline
├── tasks.md                    # Task breakdown
├── SESSION_SUMMARY.md          # Last session recap
└── START_HERE.md              # This file
```

---

## Git Branches

**main** - Stable, tested code
- TDD infrastructure ✅
- Agent termination logic ✅
- Documentation ✅

**feature/fix-telegram-bot-reliability** (current) - Bug fixes
- Issue documentation ✅
- Task breakdown ✅
- Next: Write tests and implement fixes

---

## TDD Workflow

```bash
# 1. Write failing test (RED)
touch scenarios/tests/test_telegram_bot.py
# ... write test_agent_messages_sent_to_telegram_realtime()

# 2. Run to see failure
pytest scenarios/tests/test_telegram_bot.py -v

# 3. Implement minimal fix (GREEN)
# ... modify scenarios/telegram_bot.py

# 4. Run to see pass
pytest scenarios/tests/test_telegram_bot.py -v

# 5. Refactor while keeping green
# ... improve code quality
pytest -v  # Keep running this

# 6. Commit
git add scenarios/
git commit -m "Fix: Real-time message visibility

RED: Test expected messages in Telegram
GREEN: Implemented message handler fix
Tests: All 14 passing (added 1 new test)
Coverage: scenarios/telegram_bot.py now at 45%"
```

---

## Don't Know Where to Start?

1. Read `SESSION_SUMMARY.md` (5 min)
2. Run `pytest -v` to see current test status
3. Read Task 1 in `tasks.md`
4. Create `scenarios/tests/test_telegram_bot.py`
5. Write your first failing test
6. Watch it fail
7. Make it pass
8. Celebrate! 🎉

---

## Need Help?

All answers are in these files:
- **What happened?** → SESSION_SUMMARY.md
- **What to do?** → tasks.md
- **What's broken?** → docs/telegram-bot-issues.md
- **How to work?** → docs/development-approach.md
- **How to test?** → pytest.ini, agents/tests/test_team_config.py

---

## Key Principles

1. **Tests first, always** - No code without tests
2. **RED → GREEN → REFACTOR** - Follow the TDD cycle
3. **Commit often** - After each cycle
4. **Document decisions** - Why, not just what
5. **Build right, not fast** - Quality over speed

---

**Last Updated**: 2025-11-26
**Session Status**: READY TO RESUME
**Next Session**: Pick up Task 1 from tasks.md
