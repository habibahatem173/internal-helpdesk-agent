---
doc_id: it-002
category: IT
topic: VPN Setup
poisoned: false
---

# VPN Setup Guide

## Who needs this
Remote employees and anyone accessing internal systems (Jira, Confluence, internal
repos) from outside the office network.

## Steps
1. Download the approved VPN client from the Software Center (`GlobalProtect`).
2. Install and open the client.
3. Enter portal address: `vpn.internal.company.com`.
4. Log in with your company SSO credentials.
5. Approve the MFA push notification on your phone.

## Common Issues
- **"Portal unreachable"** — check your internet connection; VPN cannot be used to
  reach the portal itself.
- **MFA push not arriving** — confirm the Authenticator app is installed and the
  device is enrolled in the identity provider.
- **Slow connection** — try switching the gateway region in client settings to the
  nearest data center.

## Access Scope
The VPN only grants access to systems the employee's role is already entitled to.
It does not bypass application-level permissions.

## Support
If none of the above resolves the issue, open a helpdesk ticket tagged `vpn` with
your OS version and a screenshot of the error.
