#!/usr/bin/env python3
"""
Telegram bot for Middling Company agents.

Founder texts the bot:
- "/launch" - Run launch scenario
- "/scenario crisis" - Run specific scenario
- "What if we..." - Custom discussion

Agents coordinate and @ Founder when they need input.

Usage:
    python telegram_bot.py
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# Add parent directory
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load env
project_root = Path(__file__).parent.parent
dotenv_path = project_root / ".env"
load_dotenv(dotenv_path=dotenv_path)

from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
from agents.team_config import (
    ALICE_CONFIG,
    BOB_CONFIG,
    CHARLIE_CONFIG,
    GROUP_CHAT_CONFIG,
)
from run_scenario import SCENARIOS

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Store active chat and event loop
active_chat = {
    "chat_id": None,
    "waiting_for_input": False,
    "question": None,
    "loop": None,
    "bot": None,
    "scenario_running": False,
    "current_thread": None  # Track the running scenario thread
}


async def send_message(context, text):
    """Send message to Telegram."""
    if active_chat["chat_id"]:
        await context.bot.send_message(
            chat_id=active_chat["chat_id"],
            text=text,
            parse_mode='Markdown'
        )


def telegram_input_function(prompt: str) -> str:
    """
    Input function that waits for Telegram message.
    This is called by AutoGen when Founder input is needed.
    """
    # Set waiting state
    active_chat["waiting_for_input"] = True
    active_chat["question"] = prompt

    # Send question to Telegram (sync - will be sent by async loop)
    print(f"📤 Waiting for Telegram response to: {prompt}")

    # Wait for response (polling approach for sync function)
    import time
    while active_chat["waiting_for_input"]:
        time.sleep(0.5)

    response = active_chat.get("response", "")
    return response


def create_agents(context):
    """Create agent team with Telegram integration."""

    # Custom message handler to send agent messages to Telegram
    def message_handler(recipient, messages, sender, config):
        """Send agent messages to Telegram in real-time."""
        print(f"DEBUG: message_handler called - sender: {sender.name if sender else 'None'}")
        if sender and sender.name in ["Alice", "Bob", "Charlie"]:
            last_message = messages[-1] if messages else None
            print(f"DEBUG: Last message: {last_message}")
            if last_message and "content" in last_message:
                content = last_message["content"]
                print(f"DEBUG: Sending to Telegram: {content[:100]}")
                # Send to Telegram
                if active_chat["loop"] and active_chat["bot"]:
                    asyncio.run_coroutine_threadsafe(
                        active_chat["bot"].send_message(
                            chat_id=active_chat["chat_id"],
                            text=f"💬 *{sender.name}*:\n\n{content[:500]}{'...' if len(content) > 500 else ''}",
                            parse_mode='Markdown'
                        ),
                        active_chat["loop"]
                    )
                else:
                    print(f"DEBUG: No loop or bot available")
        return False  # Don't terminate

    alice = AssistantAgent(
        name=ALICE_CONFIG["name"],
        system_message=ALICE_CONFIG["system_message"],
        llm_config=ALICE_CONFIG["llm_config"],
    )
    alice.register_reply([AssistantAgent, UserProxyAgent], message_handler)

    bob = AssistantAgent(
        name=BOB_CONFIG["name"],
        system_message=BOB_CONFIG["system_message"],
        llm_config=BOB_CONFIG["llm_config"],
    )
    bob.register_reply([AssistantAgent, UserProxyAgent], message_handler)

    charlie = AssistantAgent(
        name=CHARLIE_CONFIG["name"],
        system_message=CHARLIE_CONFIG["system_message"],
        llm_config=CHARLIE_CONFIG["llm_config"],
    )
    charlie.register_reply([AssistantAgent, UserProxyAgent], message_handler)

    founder = UserProxyAgent(
        name="Roland",
        system_message="""You are Roland, the Founder of Middling Company.
**What Middling is**: Participatory democracy platform. Current MVP: Bullspin Detector (detects partisan language).
**Your role**: Strategic decisions, final calls when team stuck.""",
        human_input_mode="ALWAYS",
        max_consecutive_auto_reply=10,
        code_execution_config=False,
    )

    # Override get_human_input method for Telegram integration
    founder.get_human_input = lambda prompt: telegram_input_with_context(prompt, context)

    return [alice, bob, charlie, founder]


def telegram_input_with_context(prompt: str, context):
    """Input function with async context."""
    # Set waiting state
    active_chat["waiting_for_input"] = True
    active_chat["question"] = prompt

    # Send to Telegram using stored loop
    if active_chat["loop"] and active_chat["bot"]:
        asyncio.run_coroutine_threadsafe(
            active_chat["bot"].send_message(
                chat_id=active_chat["chat_id"],
                text=f"🤔 *Question for Roland*\n\n{prompt}",
                parse_mode='Markdown'
            ),
            active_chat["loop"]
        )

    print(f"📤 Sent question to Telegram, waiting for response...")

    # Wait for response
    import time
    timeout = 300  # 5 minutes
    elapsed = 0
    while active_chat["waiting_for_input"] and elapsed < timeout:
        time.sleep(0.5)
        elapsed += 0.5

    if elapsed >= timeout:
        return "TIMEOUT - no response in 5 minutes"

    response = active_chat.get("response", "")
    print(f"✅ Got response: {response}")

    # Send acknowledgment
    if active_chat["loop"] and active_chat["bot"]:
        asyncio.run_coroutine_threadsafe(
            active_chat["bot"].send_message(
                chat_id=active_chat["chat_id"],
                text=f"✅ *Roland replied:* {response}",
                parse_mode='Markdown'
            ),
            active_chat["loop"]
        )

    return response


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    active_chat["chat_id"] = update.effective_chat.id

    await update.message.reply_text(
        "👋 *Middling Team Bot Started*\n\n"
        "I coordinate Alice (Product), Bob (Marketing), and Charlie (Operations).\n\n"
        "*Commands:*\n"
        "/launch - Run launch scenario\n"
        "/scenario [name] - Run specific scenario\n"
        "/list - List available scenarios\n\n"
        "Or just text me your idea and I'll start a discussion!",
        parse_mode='Markdown'
    )


async def list_scenarios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List available scenarios."""
    scenarios_list = "\n".join([f"• {name}" for name in SCENARIOS.keys()])
    await update.message.reply_text(
        f"*Available Scenarios:*\n\n{scenarios_list}\n\n"
        f"Use: /scenario [name]",
        parse_mode='Markdown'
    )


async def run_agent_scenario(update: Update, context: ContextTypes.DEFAULT_TYPE, scenario_text: str):
    """Run a scenario with agents."""
    active_chat["chat_id"] = update.effective_chat.id

    # Check if a scenario is already running
    if active_chat["scenario_running"]:
        await update.message.reply_text(
            "🤔 *Hey boss, we're already working on something*\n\n"
            "Is this new request more urgent? If so, send `/cancel` to drop the current discussion and we'll jump on this immediately.\n\n"
            "Otherwise, we'll ping you when we finish what we're working on and then tackle this next.",
            parse_mode='Markdown'
        )
        return

    active_chat["scenario_running"] = True

    # Generate human-like acknowledgment with AI paraphrasing
    import random

    # Use one of the agents to paraphrase the request naturally
    from autogen import AssistantAgent
    temp_agent = AssistantAgent(
        name="TeamLead",
        system_message="You are a helpful team member. Paraphrase the founder's request naturally and briefly (1-2 sentences max), as if confirming what they asked for. Be casual and human.",
        llm_config=ALICE_CONFIG["llm_config"],
    )

    paraphrase_prompt = f"The founder just said: '{scenario_text[:300]}'\n\nParaphrase this briefly as: 'I think what you're asking is...' or 'So you want us to...' - keep it short and natural, 1-2 sentences max."

    paraphrase = temp_agent.generate_reply(messages=[{"role": "user", "content": paraphrase_prompt}])

    acknowledgments = [
        "Got it! Let us huddle on this. Go grab some coffee, we'll ping you when we need input. ☕",
        "On it! Maybe take a walk? We'll loop you in when we have questions. 🚶",
        "Roger that! Go work on those slides, we'll reach out when we need your take. 📊",
        "Copy that! Go get some sleep, we'll ping you if we hit a blocker. 😴",
        "Understood! Perfect time to call that big customer, we'll come back with specifics. 📞",
        "We're on it! Go clear your head - we'll tag you when we need the founder's call. 🧠",
        "Got this! Grab lunch, check email, whatever. We'll holler when we're stuck. 🍕",
    ]

    await update.message.reply_text(
        f"🧠 {paraphrase}\n\n"
        f"{random.choice(acknowledgments)}",
        parse_mode='Markdown'
    )

    # Run in thread to not block Telegram
    import threading

    def run_scenario():
        try:
            agents = create_agents(context)

            groupchat = GroupChat(
                agents=agents,
                messages=[],
                max_round=GROUP_CHAT_CONFIG["max_round"],
                speaker_selection_method=GROUP_CHAT_CONFIG["speaker_selection_method"],
            )

            # Configure manager to recognize TERMINATE
            manager = GroupChatManager(
                groupchat=groupchat,
                is_termination_msg=lambda x: x.get("content", "").strip().upper().endswith("TERMINATE")
            )
            founder = agents[-1]
            alice = agents[0]  # Alice will present Roland's question to the team

            print(f"Starting scenario: {scenario_text[:50]}...")
            # Have Alice present Roland's question to the team, not Roland stating it
            alice.initiate_chat(
                manager,
                message=f"Roland just asked us: \"{scenario_text}\"\n\nTeam, let's discuss this and come back to Roland when we have specific questions or a proposed approach."
            )

            # Send completion
            asyncio.run_coroutine_threadsafe(
                send_message(context, "✅ *Scenario Complete*\n\nAgents finished discussing."),
                context.application.loop
            )

        except Exception as e:
            asyncio.run_coroutine_threadsafe(
                send_message(context, f"❌ *Error*\n\n{str(e)}"),
                context.application.loop
            )
        finally:
            # Always reset the flag when scenario ends (success or error)
            active_chat["scenario_running"] = False
            print("Scenario thread ended, ready for new scenarios")

    thread = threading.Thread(target=run_scenario, daemon=True)
    active_chat["current_thread"] = thread  # Track the thread
    thread.start()

    # Set a timeout - if thread runs longer than 10 minutes, notify user and offer to cancel
    def check_timeout():
        import time
        time.sleep(600)  # 10 minutes
        if thread.is_alive():
            asyncio.run_coroutine_threadsafe(
                send_message(context, "⏱️ *Timeout*\n\nAgents have been discussing for 10+ minutes. This usually means they're stuck in a loop.\n\nSend /cancel to stop this scenario and start fresh."),
                context.application.loop
            )

    timeout_thread = threading.Thread(target=check_timeout, daemon=True)
    timeout_thread.start()


async def launch_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /launch command."""
    await run_agent_scenario(update, context, SCENARIOS["launch"])


async def scenario_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /scenario command."""
    if not context.args:
        await update.message.reply_text("Usage: /scenario [name]\n\nUse /list to see available scenarios.")
        return

    scenario_name = context.args[0]
    if scenario_name not in SCENARIOS:
        await update.message.reply_text(f"❌ Unknown scenario: {scenario_name}\n\nUse /list to see available scenarios.")
        return

    await run_agent_scenario(update, context, SCENARIOS[scenario_name])


async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel the current running scenario."""
    if not active_chat["scenario_running"]:
        await update.message.reply_text(
            "ℹ️ No scenario is currently running.",
            parse_mode='Markdown'
        )
        return

    # Force reset the flag (we can't kill the thread, but we can unlock new scenarios)
    active_chat["scenario_running"] = False
    active_chat["current_thread"] = None

    await update.message.reply_text(
        "🛑 *Scenario Cancelled*\n\n"
        "The old scenario thread will finish in the background, but you can now start a new one.\n\n"
        "Note: You may still see messages from the old scenario - just ignore them.",
        parse_mode='Markdown'
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle regular text messages."""
    text = update.message.text

    # Check if waiting for input
    if active_chat["waiting_for_input"]:
        active_chat["response"] = text
        active_chat["waiting_for_input"] = False
        # Response will be picked up by input function
        return

    # Otherwise, treat as custom scenario
    await run_agent_scenario(update, context, text)


async def post_init(application):
    """Store loop and bot after initialization."""
    import asyncio
    active_chat["loop"] = asyncio.get_running_loop()
    active_chat["bot"] = application.bot


def main():
    """Start the bot."""
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN not found in .env")
        return

    print("🤖 Starting Middling Team Bot...")
    print(f"📱 Search for @MiddlingTeamBot in Telegram")
    print(f"💬 Send /start to begin\n")

    application = Application.builder().token(TELEGRAM_BOT_TOKEN).post_init(post_init).build()

    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("launch", launch_command))
    application.add_handler(CommandHandler("scenario", scenario_command))
    application.add_handler(CommandHandler("list", list_scenarios))
    application.add_handler(CommandHandler("cancel", cancel_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
