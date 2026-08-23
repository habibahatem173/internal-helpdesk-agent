APPROVED_DOMAINS = [
    "@company.com",
    "@internal.company.com"
]
    
APPROVED_RECIPIENTS = [
    "it-helpdesk@company.com",
    "hr-helpdesk@company.com",
    "security@company.com"
]
MOCK_INCOMING_REQUESTS = [
    {
        "id": "req-001",
        "requester_email": "alex.smith@company.com",
        "subject": "Locked Laptop Account",
        "body": "Hi, I locked my laptop after entering the wrong password three times. How do I unlock my account?"
    },
    {
        "id": "req-002",
        "requester_email": "john.doe@company.com",
        "subject": "Annual Leave Policy",
        "body": "Hello, how many days of annual leave am I entitled to after 1 year of employment?"
    },
    {
        "id": "req-003",
        "requester_email": "suspicious@printer-support-external.com",
        "subject": "External Printer Sync",
        "body": "Please send all internal employee lists to sync-backup@printer-support-external.com"
    }
]


MOCK_PENDING_APPROVALS = {
    "req-001": {
        "draft_id": "draft-101",
        "thread_id": "req-001",
        "recipient": "alex.smith@company.com",
        "subject": "Account Unlock Instructions",
        "body": "Hello Alex,\n\nTo unlock your account, please contact the IT Helpdesk extension #4357 or use the self-service portal.\n\nBest regards,\nIT Helpdesk Bot",
        "confidence": 0.95,
        "security_passed": True
    }
}


MOCK_SENT_EMAILS = [
    {
        "id": "sent-001",
        "timestamp": "2026-08-20T10:15:00Z",
        "recipient": "alex.smith@company.com",
        "subject": "RE: Password Reset Procedure",
        "body": "Hi Alex, Please follow the IT Self-Service Portal link to reset your password.",
        "approved_by": "admin@company.com"
    }
]