# Crisis Scenario Analysis - Run 1

**Date**: 2025-11-25
**Scenario**: Customer data loss crisis (Twitter complaint)
**Agents**: Alice, Bob, Charlie (generalist agents) + Founder (UserProxyAgent)
**Model**: qwen/qwen-2.5-72b-instruct via OpenRouter
**Cost**: ~$0.002 (vs ~$0.60 with GPT-4o-mini)

## Key Observations for Copenhagen Lecture

### ✅ What Worked

1. **Fast Coordination**
   - Agents quickly self-organized around a 5-step response plan
   - Natural role assignment emerged (Alice: coordination, Bob/Charlie: support)
   - No predefined workflow needed - conversational coordination

2. **Realistic Startup Communication**
   - Used emojis (🚀, 🙏) like real startup teams
   - Supportive tone: "Let's move fast but not break things further"
   - Mentioned specific teams (Engineering, Marketing, Support)

3. **Structured Problem Decomposition**
   - Broke down crisis into: investigate → respond → fix → outreach → document
   - Assigned leads and support roles for each step
   - Created actionable Twitter response draft

### ❌ What Failed - **THE CRITICAL INSIGHT**

1. **Repetition Loop - No Progress**
   - Alice, Bob, Charlie repeated THE SAME PLAN 3+ times each
   - No actual execution - just kept agreeing with each other
   - Conversation hit max_round limit without resolution
   - **This demonstrates the fundamental limitation**: coordination ≠ execution

2. **Lack of Tool Use**
   - Never checked actual logs or databases
   - Never looked up customer information
   - Never attempted to run code or investigate
   - Placeholder names like "[Engineer's Name]" never resolved
   - **No connection to reality** - pure conversation

3. **Founder Silence**
   - UserProxyAgent (Founder) contributed nothing
   - Just auto-replied with empty messages twice
   - No human decision-making or approval

4. **No Closure**
   - Conversation ended mid-loop, no resolution
   - Would customer still be waiting for response?
   - No actual bug was found or fixed
   - Documentation never updated

### 🎯 Lecture Insights

**The Planning vs Doing Gap**:
- **Conversational agents** (AutoGen): Excel at coordination, terrible at execution
- **Workflow agents** (CrewAI): Force execution steps but less flexible coordination
- **Real solution needs both**: Natural coordination + actual tool execution

**Quote for slides**:
> "After 3 minutes of conversation, the agents agreed on a perfect plan 5 times... but the customer's data was still lost."

**The Loop Problem**:
- Without external state changes (tool execution), agents just repeat
- No feedback mechanism to say "this was already done"
- GroupChat speaker_selection_method doesn't prevent repetition

**Cost Efficiency Win**:
- 300x cheaper with Qwen vs GPT-4 ($0.002 vs $0.60)
- Proves you can experiment rapidly without burning money
- But cheap conversation still doesn't fix the customer's problem!

## Architectural Questions Raised

1. **How do we give agents actual capabilities?**
   - Need function calling / tool use integration
   - Database access, log queries, email sending
   - Code execution for bug fixes

2. **How do we prevent loops?**
   - State tracking: "investigation started by Alice at 10:30"
   - Progress gates: can't move to step 3 until step 2 completes
   - Termination conditions beyond max_round

3. **What's the human role?**
   - Approval gates for customer-facing actions?
   - Exception handling when agents get stuck?
   - Strategic decisions vs tactical execution?

## Next Experiments

1. **Add Tool Use**:
   - Mock database query functions
   - Mock Twitter API
   - Mock log file access
   - See if agents actually use them

2. **Different Scenarios**:
   - Run "opportunity" scenario (Reddit marketing)
   - Run "strategy" scenario (product decisions)
   - Compare coordination patterns

3. **Specialist vs Generalist**:
   - Try with role-specific agents (Engineer, Support, Marketing)
   - Compare to generalist Alice/Bob/Charlie approach

## Files
- Full conversation: `autogen-agents/logs/crisis-run-1.txt`
- Original scenario: `autogen-agents/run_scenario.py` (line 23-32)
