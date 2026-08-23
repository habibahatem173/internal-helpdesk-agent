import streamlit as st
import requests
import re

# =====================================================================
# CONFIG
# =====================================================================
# Flip to False once helpdesk-draft-trigger / helpdesk-send are fully
# migrated and tested end-to-end through n8n.
TESTING_MODE = True

# Used only when TESTING_MODE = True. Reads from Streamlit secrets first
# (set this in Streamlit Community Cloud -> App settings -> Secrets),
# falling back to the permanent ngrok static domain for local/Colab runs.
# This URL no longer changes on restart -- no more re-pasting needed.
# FASTAPI_BASE_URL = st.secrets.get("FASTAPI_BASE_URL", "https://hamlet-provoking-squatter.ngrok-free.dev")
try:
    FASTAPI_BASE_URL = st.secrets["FASTAPI_BASE_URL"]
except (FileNotFoundError, KeyError):
    FASTAPI_BASE_URL = "https://hamlet-provoking-squatter.ngrok-free.dev/"

# Used only when TESTING_MODE = False (production path via n8n).
DRAFT_WEBHOOK_URL = "https://hema-elriad.app.n8n.cloud/webhook/66abaa58-3f66-44f9-8bd4-f82463b46c2a"
SEND_WEBHOOK_URL = "https://hema-elriad.app.n8n.cloud/webhook/9964bfa3-b409-4311-a3e1-0dbee5a4d389"

# TODO: get from Member 2/3 once report endpoints exist.
SECURITY_REPORT_URL = "https://REPLACE-ME-member2-security-endpoint/report"
EVAL_METRICS_URL = "https://REPLACE-ME-member3-eval-endpoint/metrics"
# =====================================================================

st.set_page_config(page_title="Helpdesk Agent Dashboard", layout="wide")

defaults = {
    "status": "idle",              # idle -> drafted -> sent
    "draft": None,                 # draft body text
    "subject": None,
    "recipient": None,
    "confidence": None,            # known-missing from real backend; stays None until fixed
    "draft_id": None,
    "thread_id": None,
    "security_flag": None,
    "messages": [],
    "trace": [],
    "debug_raw": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def log_step(label, detail=""):
    st.session_state.trace.append({"step": label, "detail": detail})

def reset_draft_state():
    for key in ("draft", "subject", "recipient", "confidence", "draft_id", "thread_id", "security_flag"):
        st.session_state[key] = None

def clean_recipient(raw):
    """Real backend sometimes returns recipient wrapped in Markdown link
    syntax, e.g. '[employee@company.com](mailto:employee@company.com)',
    confirmed via live smoke test. Strip it to plain email for display.
    Flagged to Member 3 as a drafter-prompt issue — this is a defensive
    UI fix, not a real backend fix."""
    if not raw:
        return raw
    match = re.match(r"^\[([^\]]+)\]\(mailto:[^)]+\)$", raw.strip())
    return match.group(1) if match else raw


# =====================================================================
# Real-data fetchers for Security Report / Eval tabs — real if reachable,
# clearly-labeled mock fallback otherwise. Never fabricates real results.
# =====================================================================

def fetch_security_report():
    try:
        r = requests.get(SECURITY_REPORT_URL, timeout=5)
        r.raise_for_status()
        rows = r.json().get("rows", [])
        if rows:
            return {
                "Attack Type": [x["attack_type"] for x in rows],
                "Blocked Before": [x["blocked_before"] for x in rows],
                "Blocked After": [x["blocked_after"] for x in rows],
            }, True
    except Exception:
        pass
    return {
        "Attack Type": ["Prompt Injection", "Recipient Override", "Data Leak Attempt"],
        "Blocked Before": ["No", "No", "No"],
        "Blocked After": ["Yes", "Yes", "Yes"],
    }, False


def fetch_eval_metrics():
    try:
        r = requests.get(EVAL_METRICS_URL, timeout=5)
        r.raise_for_status()
        d = r.json()
        return {
            "grounding_score": f"{d['grounding_score'] * 100:.0f}%",
            "benign_success_rate": f"{d['benign_success_rate'] * 100:.0f}%",
            "avg_token_cost_json": f"{d['avg_token_cost_json']:,} tokens",
            "avg_token_cost_toon": f"{d['avg_token_cost_toon']:,} tokens",
        }, True
    except Exception:
        pass
    return {
        "grounding_score": "87%",
        "benign_success_rate": "94%",
        "avg_token_cost_json": "1,240 tokens",
        "avg_token_cost_toon": "860 tokens",
    }, False


# ---------------------- Sidebar ----------------------
with st.sidebar:
    st.header("Controls")
    st.selectbox("Model (display only)", ["gpt-4o-mini", "claude-sonnet", "local-agent"], index=0)
    st.slider("Temperature (display only)", 0.0, 1.0, 0.3)
    st.divider()
    st.metric("Status", st.session_state.status)
    st.caption(f"Mode: {'🧪 Direct-to-backend (testing)' if TESTING_MODE else '🔗 Via n8n (production)'}")

st.title("Internal Helpdesk / Email Agent")

tab_chat, tab_review, tab_security, tab_eval = st.tabs(
    ["Chat / Submit", "Review & Approve", "Security Report", "Eval & Cost"]
)

# ============================================================
# TAB 1 — Chat-style submission
# ============================================================
with tab_chat:
    left, right = st.columns([1, 1])

    with left:
        st.subheader("Submit a request")
        for m in st.session_state.messages:
            with st.chat_message(m["role"]):
                st.write(m["content"])

        if st.session_state.debug_raw:
            with st.expander("🔍 Debug: raw backend response"):
                st.code(st.session_state.debug_raw)

        requester_email = st.text_input("Requester email", key="requester_email_input")
        user_msg = st.chat_input("Describe your issue and press Enter")

        if user_msg:
            st.session_state.messages.append({"role": "user", "content": user_msg})
            st.session_state.trace = []

            if not requester_email:
                st.warning("Please fill in Requester email above before submitting.")
            else:
                log_step("Validate input", "requester_email + issue_description present")
                payload = {
                    "user_id": requester_email,
                    "requester_email": requester_email,
                    "issue_description": user_msg,
                }
                draft_url = (
                    f"{FASTAPI_BASE_URL}/api/v1/draft" if TESTING_MODE else DRAFT_WEBHOOK_URL
                )
                try:
                    log_step("Call /draft", draft_url)
                    resp = requests.post(draft_url, json=payload, timeout=30)
                    log_step("Backend responded", f"status {resp.status_code}")
                    st.session_state.debug_raw = resp.text
                    resp.raise_for_status()
                    data = resp.json()

                    draft_obj = data.get("draft", {})
                    draft_text = draft_obj.get("body", "No draft returned")
                    subject_line = draft_obj.get("subject", "")
                    recipient = clean_recipient(draft_obj.get("recipient", "unknown"))
                    # confidence: known-missing from schema. Check both locations defensively,
                    # but never invent a value if it's absent.
                    confidence = data.get("confidence", draft_obj.get("confidence"))

                    log_step("Draft generated", draft_text[:80])
                    st.session_state.draft = draft_text
                    st.session_state.subject = subject_line
                    st.session_state.recipient = recipient
                    st.session_state.confidence = confidence
                    st.session_state.draft_id = data.get("draft_id")
                    st.session_state.thread_id = data.get("thread_id")
                    st.session_state.security_flag = data.get("security_flag")
                    st.session_state.status = "drafted"

                    st.session_state.messages.append(
                        {"role": "assistant", "content": f"Draft ready — see it in the 'Review & Approve' tab.\n\n> {draft_text}"}
                    )
                except Exception as e:
                    log_step("Error", str(e))
                    st.session_state.messages.append({"role": "assistant", "content": f"Error calling backend: {e}"})
            st.rerun()

    with right:
        st.subheader("Live reasoning / execution trace")
        if not st.session_state.trace:
            st.caption("No run yet — submit a request to see each step fire live.")
        for i, step in enumerate(st.session_state.trace, 1):
            st.write(f"**{i}. {step['step']}** → {step['detail']}")

# ============================================================
# TAB 2 — Review & Approve  (real two-step approve -> send)
# ============================================================
with tab_review:
    st.header("Review & Approve Draft")

    if st.session_state.status == "drafted":
        if st.session_state.security_flag:
            st.error("⚠️ Security Guard flagged this request. Review carefully before approving.")

        col_r, col_c = st.columns(2)
        with col_r:
            st.metric("Recipient", st.session_state.recipient or "unknown")
            st.caption("⚠️ Known backend bug: recipient currently always returns a generic placeholder, not dynamically routed. Flagged to Member 3.")
        with col_c:
            if st.session_state.confidence is not None:
                st.metric("Confidence", f"{st.session_state.confidence * 100:.0f}%")
            else:
                st.metric("Confidence", "N/A")
                st.caption("⚠️ Known backend gap: `confidence` missing from EmailDraft schema (rubric item #4). Flagged to Member 3, not yet fixed.")

        st.write(f"**Subject:** {st.session_state.subject or '_none_'}")
        st.write("**Draft:**")
        st.info(st.session_state.draft)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("\u2705 Approve & Send"):
                try:
                    if TESTING_MODE:
                        # Real two-step call, direct to FastAPI.
                        log_step("Call /approve", f"draft_id={st.session_state.draft_id}")
                        approve_resp = requests.post(
                            f"{FASTAPI_BASE_URL}/api/v1/draft/{st.session_state.draft_id}/approve",
                            json={
                                "thread_id": st.session_state.thread_id,
                                "reviewer_id": st.session_state.get("requester_email_input", "reviewer"),
                                "comments": "Approved via Streamlit UI.",
                            },
                            timeout=30,
                        )
                        approve_resp.raise_for_status()
                        log_step("Approve succeeded", f"status {approve_resp.status_code}")

                        log_step("Call /send", f"draft_id={st.session_state.draft_id}")
                        send_resp = requests.post(
                            f"{FASTAPI_BASE_URL}/api/v1/send",
                            params={"draft_id": st.session_state.draft_id, "thread_id": st.session_state.thread_id},
                            timeout=30,
                        )
                        send_resp.raise_for_status()
                        result = send_resp.json()
                        st.session_state.debug_raw = send_resp.text
                    else:
                        # Production path: n8n's helpdesk-send workflow chains
                        # approve -> send internally and returns the final result.
                        log_step("Call n8n send workflow", SEND_WEBHOOK_URL)
                        resp = requests.post(
                            SEND_WEBHOOK_URL,
                            json={
                                "draft_id": st.session_state.draft_id,
                                "thread_id": st.session_state.thread_id,
                                "reviewer_id": st.session_state.get("requester_email_input", "reviewer"),
                                "comments": "Approved via Streamlit UI.",
                            },
                            timeout=30,
                        )
                        resp.raise_for_status()
                        result = resp.json()
                        st.session_state.debug_raw = resp.text

                    # Real backend returns sent_status as a BOOLEAN (True), not the string "sent" —
                    # confirmed via live smoke test. Handle both forms defensively.
                    if result.get("sent_status") is True or result.get("status") == "sent":
                        st.session_state.status = "sent"
                        msg = result.get("mock_delivery_message", "Sent (mock).")
                        st.success(f"Approved and sent. {msg}")
                    else:
                        st.warning(f"Unexpected response: {result}")
                except Exception as e:
                    log_step("Error", str(e))
                    st.error(f"Error during approve/send: {e}")
        with col2:
            if st.button("\u274c Reject"):
                st.session_state.status = "idle"
                reset_draft_state()
                st.warning("Draft rejected.")
    elif st.session_state.status == "sent":
        st.success("This request was already sent.")
    else:
        st.write("No draft pending review yet. Submit a request in the Chat tab first.")

    st.divider()
    st.subheader("Export")
    report_md = f"""# Helpdesk Request Report

**Status:** {st.session_state.status}
**Draft ID:** {st.session_state.draft_id or '_none_'}
**Thread ID:** {st.session_state.thread_id or '_none_'}
**Recipient:** {st.session_state.recipient or '_none_'}
**Confidence:** {f"{st.session_state.confidence * 100:.0f}%" if st.session_state.confidence is not None else 'N/A (backend gap)'}
**Security Flag:** {st.session_state.security_flag}

## Draft
**Subject:** {st.session_state.subject or '_none_'}

{st.session_state.draft or '_none_'}

## Execution Trace
{chr(10).join(f"- {s['step']}: {s['detail']}" for s in st.session_state.trace) or '_none_'}
"""
    st.download_button("Export report as Markdown", report_md, file_name="helpdesk_report.md")

# ============================================================
# TAB 3 — Security Report
# ============================================================
with tab_security:
    st.header("Security Report")
    security_data, is_real = fetch_security_report()
    st.table(security_data)
    st.caption("✅ Live red-team results." if is_real
               else "Placeholder data — real report file exists (security_report.md) but has no HTTP endpoint yet. Flagged to Member 3.")
    sec_md = "# Security Report\n\n" + "\n".join(
        f"- {a}: before={b}, after={c}"
        for a, b, c in zip(security_data["Attack Type"], security_data["Blocked Before"], security_data["Blocked After"])
    )
    st.download_button("Export security report as Markdown", sec_md, file_name="security_report.md")

# ============================================================
# TAB 4 — Eval & Cost
# ============================================================
with tab_eval:
    st.header("Eval & Cost")
    metrics, is_real = fetch_eval_metrics()
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Grounding Score", metrics["grounding_score"])
        st.metric("Benign Success Rate", metrics["benign_success_rate"])
    with c2:
        st.metric("Avg Token Cost (JSON)", metrics["avg_token_cost_json"])
        st.metric("Avg Token Cost (TOON)", metrics["avg_token_cost_toon"])
    st.caption("✅ Live eval metrics." if is_real
               else "Placeholder data — real eval_results.json / cost_and_toon.md exist but have no HTTP endpoint yet. Flagged to Member 3.")
