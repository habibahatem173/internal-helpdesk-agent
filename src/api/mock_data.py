# قائمة الموظفين والإيميلات المصرح بالإرسال لها داخل الشركة
APPROVED_RECIPIENTS = [
    "alex.smith@company.com",
    "john.doe@company.com",
    "hr-team@company.com",
    "it-support@company.com"
]

APPROVED_DOMAINS = [
    "@company.com"
]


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
    }
]




MOCK_PENDING_APPROVALS = [
    {
        "draft_id": "draft-101",
        "recipient": "alex.smith@company.com",
        "subject": "Account Unlock Instructions",
        "body": "Hello Alex,\n\nTo unlock your account, please contact the IT Helpdesk extension #4357.\n\nBest regards,\nIT Helpdesk Bot",
        "confidence": 0.95,
        "security_passed": True
    }
]