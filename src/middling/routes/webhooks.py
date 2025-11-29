"""Webhook endpoints for external integrations."""

from fastapi import APIRouter, BackgroundTasks, Request

router = APIRouter()


@router.post("/github")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
) -> dict:
    """Handle GitHub webhook events.

    This endpoint receives webhooks from GitHub for:
    - Issue events (created, labeled, etc.)
    - PR events (opened, merged, etc.)
    - Discussion events

    Configure in GitHub repo settings:
    Settings > Webhooks > Add webhook
    Payload URL: https://your-domain/webhooks/github
    Content type: application/json
    """
    payload = await request.json()
    event = request.headers.get("X-GitHub-Event", "unknown")
    action = payload.get("action", "unknown")

    # Log the event (expand this based on your needs)
    result = {
        "received": True,
        "event": event,
        "action": action,
    }

    # Route based on event type
    if event == "issues":
        labels = [label["name"] for label in payload.get("issue", {}).get("labels", [])]
        result["labels"] = labels

        # TODO: Trigger appropriate agent based on labels
        # Example: if "agent:support" in labels, trigger support scenario

    elif event == "pull_request":
        result["pr_number"] = payload.get("pull_request", {}).get("number")

    elif event == "discussion":
        result["discussion_id"] = payload.get("discussion", {}).get("id")

    return result
