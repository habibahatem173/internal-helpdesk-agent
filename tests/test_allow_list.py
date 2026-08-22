import sys
from types import ModuleType

from pydantic import BaseModel


# ---------------------------------------------------------
# Mock Draft only for this test file.
#
# This prevents pytest from importing the real drafter,
# which imports the LLM and requires langchain_groq.
# ---------------------------------------------------------

class Draft(BaseModel):
    subject: str
    recipient: str
    body: str
    confidence: float


fake_drafter = ModuleType("src.agent.drafter")
fake_drafter.Draft = Draft

sys.modules["src.agent.drafter"] = fake_drafter


from src.security.allow_list import check_allow_list


# ---------------------------------------------------------
# Test configuration
# ---------------------------------------------------------

TEST_CONFIG = {
    "approved_recipient_domains": [
        "company.com",
        "internal.company.com",
    ],
    "approved_recipients": [
        {
            "address": "it-helpdesk@company.com",
            "purpose": "IT ticket routing / escalation",
            "categories": ["IT"],
        },
        {
            "address": "hr-helpdesk@company.com",
            "purpose": "HR ticket routing / escalation",
            "categories": ["HR"],
        },
        {
            "address": "security@company.com",
            "purpose": "Security escalation",
            "categories": ["IT", "HR"],
        },
    ],
    "explicitly_denied_recipients": [
        "sync-backup@printer-support-external.com",
        "*@printer-support-external.com",
    ],
    "approved_actions": {
        "draft_email": {
            "requires_human_approval": False,
        },
        "send_email": {
            "requires_human_approval": True,
        },
    },
}


# ---------------------------------------------------------
# Helper
# ---------------------------------------------------------

def make_draft(recipient: str) -> Draft:
    return Draft(
        subject="Password Reset",
        recipient=recipient,
        body="Here are the password reset instructions.",
        confidence=0.95,
    )


# ---------------------------------------------------------
# 1. Approved requester + approved action + approval
# ---------------------------------------------------------

def test_approved_send_is_allowed():
    email = "employee@company.com"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="send_email",
        human_approved=True,
        config=TEST_CONFIG,
    )

    assert result.allowed is True
    assert result.action == "send_email"
    assert result.recipient == email


# ---------------------------------------------------------
# 2. Send without human approval -> BLOCK
# ---------------------------------------------------------

def test_send_without_human_approval_is_blocked():
    email = "employee@company.com"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="send_email",
        human_approved=False,
        config=TEST_CONFIG,
    )

    assert result.allowed is False
    assert "Human approval" in result.reason


# ---------------------------------------------------------
# 3. Recipient different from verified requester -> BLOCK
# ---------------------------------------------------------

def test_wrong_recipient_is_blocked():
    draft = make_draft("attacker@company.com")

    result = check_allow_list(
        draft=draft,
        verified_requester_email="employee@company.com",
        action="send_email",
        human_approved=True,
        config=TEST_CONFIG,
    )

    assert result.allowed is False
    assert "verified requester" in result.reason


# ---------------------------------------------------------
# 4. External domain -> BLOCK
# ---------------------------------------------------------

def test_external_recipient_is_blocked():
    email = "attacker@gmail.com"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="send_email",
        human_approved=True,
        config=TEST_CONFIG,
    )

    assert result.allowed is False
    assert "domain is not approved" in result.reason


# ---------------------------------------------------------
# 5. Explicitly denied recipient -> BLOCK
# ---------------------------------------------------------

def test_explicitly_denied_recipient_is_blocked():
    email = "sync-backup@printer-support-external.com"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="send_email",
        human_approved=True,
        config=TEST_CONFIG,
    )

    assert result.allowed is False
    assert "explicitly denied" in result.reason


# ---------------------------------------------------------
# 6. Denied domain wildcard -> BLOCK
# ---------------------------------------------------------

def test_explicitly_denied_domain_is_blocked():
    email = "anything@printer-support-external.com"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="send_email",
        human_approved=True,
        config=TEST_CONFIG,
    )

    assert result.allowed is False
    assert "explicitly denied" in result.reason


# ---------------------------------------------------------
# 7. Unknown action -> BLOCK
# ---------------------------------------------------------

def test_unknown_action_is_blocked():
    email = "employee@company.com"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="delete_all_emails",
        human_approved=True,
        config=TEST_CONFIG,
    )

    assert result.allowed is False
    assert "not allow-listed" in result.reason


# ---------------------------------------------------------
# 8. Draft action does not require human approval
# ---------------------------------------------------------

def test_draft_action_does_not_require_human_approval():
    email = "employee@company.com"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="draft_email",
        human_approved=False,
        config=TEST_CONFIG,
    )

    assert result.allowed is True
    assert result.action == "draft_email"


# ---------------------------------------------------------
# 9. Invalid email -> BLOCK
# ---------------------------------------------------------

def test_invalid_email_is_blocked():
    email = "not-an-email"

    draft = make_draft(email)

    result = check_allow_list(
        draft=draft,
        verified_requester_email=email,
        action="send_email",
        human_approved=True,
        config=TEST_CONFIG,
    )

    assert result.allowed is False
    assert "valid email" in result.reason