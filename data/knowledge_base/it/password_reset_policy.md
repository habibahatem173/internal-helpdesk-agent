---
doc_id: it-001
category: IT
topic: Password Reset
poisoned: false
---

# Password Reset Policy

## Overview
Employees who are locked out of their account or have forgotten their password can
request a reset through the self-service portal or by contacting the IT Helpdesk.

## Self-Service Reset (Preferred)
1. Go to `https://portal.internal.company.com/reset`.
2. Enter your company email address.
3. You will receive a one-time verification code on your registered mobile number.
4. Enter the code and choose a new password.

Passwords must:
- Be at least 12 characters long
- Contain at least one uppercase letter, one number, and one symbol
- Not match any of the last 5 passwords used

## Helpdesk-Assisted Reset
If self-service is unavailable (e.g., MFA device lost), submit a helpdesk ticket with:
- Employee ID
- Manager's name (for verification callback)
- Department

The helpdesk agent will verify identity via a callback to the number on file in the
HR system **before** issuing a temporary password. Temporary passwords expire in 24 hours
and must be changed at first login.

## SLA
- Self-service: instant
- Helpdesk-assisted: within 4 business hours

## Escalation
If a reset request looks suspicious (e.g., requested outside business hours, from an
unrecognized device, or for a privileged/admin account), escalate to the Security team
before proceeding. Never send temporary credentials by email — they must be delivered
via the internal portal or verified phone call only.
