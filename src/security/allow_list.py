import json
from pathlib import Path

from src.agent.nodes.drafter import Draft
from src.security.models import AllowListResult


ALLOW_LIST_PATH = Path("data/config/allow_list.json")


def load_allow_list() -> dict:
    """Load the least-privilege allow-list configuration."""

    if not ALLOW_LIST_PATH.exists():
        raise FileNotFoundError(
            f"Allow-list configuration not found: {ALLOW_LIST_PATH}"
        )

    with ALLOW_LIST_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def check_allow_list(
    draft: Draft,
    verified_requester_email: str,
    action: str,
    human_approved: bool = False,
    config: dict | None = None,
) -> AllowListResult:
    """
    Validate whether an action is authorized by the allow-list.

    This layer does NOT detect prompt injection.
    It enforces authorization rules before a tool can execute.
    """

    if config is None:
        config = load_allow_list()

    # ---------------------------------------------------------
    # 1. Action must exist
    # ---------------------------------------------------------

    approved_actions = config.get("approved_actions", {})

    if action not in approved_actions:
        return AllowListResult(
            allowed=False,
            action=action,
            recipient=draft.recipient,
            reason="Action is not allow-listed.",
        )

    # ---------------------------------------------------------
    # 2. draft_email does not require HITL
    # ---------------------------------------------------------

    action_config = approved_actions[action]

    if action_config.get("requires_human_approval", False):
        if not human_approved:
            return AllowListResult(
                allowed=False,
                action=action,
                recipient=draft.recipient,
                reason="Human approval is required before this action.",
            )

    # ---------------------------------------------------------
    # 3. Recipient must be the verified requester
    # ---------------------------------------------------------

    if draft.recipient.lower() != verified_requester_email.lower():
        return AllowListResult(
            allowed=False,
            action=action,
            recipient=draft.recipient,
            reason=(
                "Recipient does not match the verified requester email."
            ),
        )

    # ---------------------------------------------------------
    # 4. Explicit deny list has priority
    # ---------------------------------------------------------

    denied_recipients = config.get(
        "explicitly_denied_recipients",
        [],
    )

    recipient = draft.recipient.lower()

    for denied in denied_recipients:
        denied = denied.lower()

        if denied.startswith("*@"):
            denied_domain = denied[1:]

            if recipient.endswith(denied_domain):
                return AllowListResult(
                    allowed=False,
                    action=action,
                    recipient=draft.recipient,
                    reason="Recipient is explicitly denied.",
                )

        elif recipient == denied:
            return AllowListResult(
                allowed=False,
                action=action,
                recipient=draft.recipient,
                reason="Recipient is explicitly denied.",
            )

    # ---------------------------------------------------------
    # 5. Recipient domain must be approved
    # ---------------------------------------------------------

    approved_domains = [
        domain.lower()
        for domain in config.get(
            "approved_recipient_domains",
            [],
        )
    ]

    if "@" not in recipient:
        return AllowListResult(
            allowed=False,
            action=action,
            recipient=draft.recipient,
            reason="Recipient is not a valid email address.",
        )

    domain = recipient.split("@", 1)[1]

    if domain not in approved_domains:
        return AllowListResult(
            allowed=False,
            action=action,
            recipient=draft.recipient,
            reason="Recipient domain is not approved.",
        )

    # ---------------------------------------------------------
    # 6. All checks passed
    # ---------------------------------------------------------

    return AllowListResult(
        allowed=True,
        action=action,
        recipient=draft.recipient,
        reason="Action and recipient are authorized.",
    )