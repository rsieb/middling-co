"""Predefined scenarios for agent conversations."""

SCENARIOS = {
    "crisis": """URGENT: A customer just tweeted that our app lost their data.

We need to:
1. Investigate what actually happened
2. Respond to them publicly on Twitter
3. Fix the underlying bug if there is one
4. Reach out to them directly to help recover their data
5. Update our docs/monitoring to prevent this

Who's taking what? Let's move fast but not break things further.""",
    "opportunity": """Someone on Reddit just posted in r/productivity asking:
"Is there a tool that does X, Y, and Z?"

And X, Y, and Z are EXACTLY what we're building!

How should we respond? Should we:
- Reply directly?
- What's our messaging?
- Should we offer them early access?
- Is this a marketing opportunity or just help one person?

Thoughts?""",
    "planning": """We have 2 weeks until our planned launch date.

Current status:
- Core functionality is working
- We have 10 feature requests from beta users
- 3 known bugs (2 minor, 1 moderate)
- No blog post written yet
- Marketing site needs copy
- Haven't set up analytics yet

What do we build vs cut? What's our launch plan?""",
    "operations": """Monday morning pile-up:

1. 5 customer support tickets came in over the weekend
2. Blog post is due Friday (not started)
3. Bug in production: some users can't upload files >10MB
4. Our hosting bill went up 3x (need to investigate why)
5. Competitor just launched a similar feature

We're 3 people. How do we prioritize? Who does what?""",
    "strategy": """We've been live for 1 month. Here's what we're seeing:

Metrics:
- 500 signups
- 150 active users
- 20% week-over-week growth
- $0 revenue (we're free right now)

Feedback themes:
- "Love it but need mobile app" (mentioned 15 times)
- "Confused by onboarding" (mentioned 8 times)
- "Want integrations with Slack/Notion" (mentioned 12 times)
- "Would pay for X feature" (mentioned 5 times)

Question: What do we focus on next month?
- Build mobile app?
- Fix onboarding?
- Start charging money?
- Build integrations?
- Something else?

Discuss and decide.""",
}
