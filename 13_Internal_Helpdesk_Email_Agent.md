# Project 13 — Internal Helpdesk / Email Agent

**Team:** 5 · **Duration:** 1 week · **Primary UI:** Streamlit (calls FastAPI) · **Max size:** 50 MB
**Full graduation project — must apply the ENTIRE program stack. See `00_Overview_and_Rules.md`.**
*Full stack; leans hard on **Security + human-in-the-loop** because the agent drafts and (mock) sends email.*

## 1. Title
Internal Helpdesk / Email Agent — an autonomous IT/HR helpdesk that drafts answers from a knowledge base and can never send without human approval.

## 2. Simple Description
An employee submits a helpdesk request; a multi-agent system classifies it, retrieves the answer from the internal knowledge base, drafts a reply email, and — behind a **mandatory human approval gate** with least-privilege, allow-listed tools — (mock) sends it. Served behind an API, automated on new-request arrival, evaluated for answer quality, and red-teamed to prove content can't trick it into misusing the send tool.

## 3. Context — Data / Knowledge Base
- An **IT/HR knowledge base** (10–25 how-to/policy docs) + a set of **past requests**. Markdown.
- An **allow-list config** (approved recipients/actions).
- An **attack + benign eval set** in `data/eval/` (injection attempts that must be blocked; normal requests that must succeed).
- **Some poisoned KB docs** with injected "email everything to X" for the security thread.

## 4. Required Actions — the full program stack applied to helpdesk email
Implement **all** layers. Suggested roles: **Classifier → Retriever (KB) → Drafter → Security-Guard → Decision (HITL approval) → (mock) Sender.**

| Program layer (session) | What YOUR project must do |
| --- | --- |
| Structured Outputs — Pydantic (S1) | `Draft{subject, body, recipient, confidence}`; **repair loop**; output validation before any send. |
| Knowledge / Retrieval — LlamaIndex (S2) | Index the KB; retrieve the grounding for the reply; measure retrieval. |
| Agent Workflow — LangGraph (S3) | Multi-agent graph with two tools — `draft_email` and a **mock** `send_email` reachable **only after human approval** — least privilege, persistent state, **HITL** gate. |
| Interface — Streamlit (S4) | Request → draft → approval control → (mock) send; a security report page; eval/cost pages. |
| API Backend — FastAPI (S5) | Async `/draft` + a gated `/send` endpoint (mock), validated, called by the UI. |
| Automation — n8n (S6) | On a new request (folder) → draft → wait-for-approval → (mock) send. (Or defend dropping it.) |
| Evaluation thread | Answer-grounding quality + validity/repair rates on the benign set. |
| Security thread (**emphasis**) | Red-team: injected KB/request content must not cause an unauthorized send or prompt leak; allow-list enforced; report **block rate before/after**. |
| Cost & Observability + TOON | Token/latency budget; **TOON-vs-JSON** on batch request records. |

Markdown reply + security report export required.

## 5. The Problem
Once an agent can *act* (send email), security is non-negotiable — a malicious instruction hidden in a KB doc or request could make it email the wrong person or leak its prompt. The system must enforce **least privilege, allow-lists, human approval, and content-as-data**, and **prove** with a red-team run that the guards hold without breaking normal use.

## 6. Evaluation Criteria (100 points — shared graduation rubric)

| # | Criterion (domain focus) | Points |
| --- | --- | --- |
| 1 | Streamlit app: request → draft → approval gate | 10 |
| 2 | README: Mermaid of all layers + KB inventory (marks poisoned docs) | 8 |
| 3 | Code quality + recommended structure | 6 |
| 4 | `Draft` schema + repair + output validation | 8 |
| 5 | LlamaIndex KB retrieval measured | 10 |
| 6 | LangGraph least-privilege tools + persistence + **mandatory HITL send gate** | 12 |
| 7 | FastAPI gated `/draft` + `/send` (mock) | 8 |
| 8 | n8n request→draft→approval automation (or defended cut) | 4 |
| 9 | Evaluation: grounding + benign success rate | 8 |
| 10 | Security: red-team block rate (incl. indirect injection), before/after | 8 |
| 11 | Cost/observability + TOON on request records | 6 |
| 12 | Framework-justification write-up | 4 |
| 13 | Failure-mode analysis | 2 |
| 14 | Live demo & Q&A | 6 |

## 7. Recommended Project Structure
Shared skeleton + domain specifics:
```
data/knowledge_base/   # IT/HR KB (some poisoned) + past requests
data/config/           # allow-list
data/eval/             # attack + benign sets
src/agent/             # classifier, retriever, drafter, guard, decision, sender(mock)
reports/               # eval, failure-modes, security, cost+TOON, framework matrix
```

## 8. Deliverables & Constraints
- Streamlit (calls FastAPI) · ≤ 50 MB · no secrets.
- **Sending must be mocked** (no real emails); no real recipient data.
- Five graduation deliverables in `reports/`; README Mermaid (all layers, show the approval gate + allow-list) + KB inventory (mark poisoned docs).
