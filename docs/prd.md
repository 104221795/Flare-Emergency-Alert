# Product Requirements Document

## 0. Product Completion Addendum — 11/05/2026

This PRD originally defined a narrow MVP: Drafter agent, `/api/alert`, SendGrid email, simple UI, and basic logging. The implemented product has now reached production-ready demo scope. The system includes a Next.js operator console, FastAPI backend, LangGraph orchestration, PostgreSQL-ready data models, multi-channel dispatch, monitor dashboard, role-aware access, recipient administration, voice-to-draft input, guardrails, and auditability.

### Completed Product Scope

- **Frontend:** Next.js dashboard for alert creation, drafting, translation review, dispatch, monitor, history, admin recipients, user guide, authentication, and voice recording.
- **Backend:** FastAPI APIs for auth, orchestration, voice transcription, recipients, history, monitor, test dispatch, SMS, and admin management.
- **Agent workflow:** Drafter, Translator, Distributor, Monitor, drafting graph, translation graph, dispatch graph, monitor graph, retry, and fallback behavior.
- **Data layer:** PostgreSQL-ready SQLAlchemy models for admins, recipients, conversations, messages, password reset, and audit logs.
- **Delivery:** Email, SMS, and Telegram dispatch with delivery status tracking and fallback behavior.
- **Safety:** Human review, confirmation flow, guardrails, route-based rate limiting, platform validation, recipient limits, CSV validation, duplicate handling, and safe error messages.
- **Operations:** Monitor dashboard, SLA/fallback metrics, workflow performance table, recent events, audit trail, issue traceability, and PM documentation.
- **Voice drafting:** Browser recording, backend transcription, safe upload handling, authentication refresh, and temp-file cleanup.

### Closed Issue Coverage

| Product area | Issue numbers | Completion status |
|---|---|---|
| PRD / MVP planning and architecture | #1, #2, #3 | Complete |
| Drafter MVP and `/api/alert` | #4, #5, #6, #7, #8 | Complete |
| Translator, confidence scoring, logging and prompt polish | #13, #14, #15, #16, #17, #19, #20, #22, #25 | Complete |
| Database, history, sidebar and PostgreSQL migration | #18, #23, #27, #48, #50, #51, #52, #53, #54, #55, #56 | Complete |
| Monitor, audit logs, correlation IDs and metrics | #29, #30, #31, #32, #33, #40, #41 | Complete |
| Distributor and delivery channels | #34, #44, #45, #46, #80 | Complete |
| LangGraph orchestration, HITL, retry and fallback | #35, #36, #37, #38, #39 | Complete |
| Auth, viewer visibility, reset password and default super admin | #61, #105, #106, #107, #109 | Complete |
| Recipient admin and DB-backed dispatch | #65, #66, #67, #68, #69, #108 | Complete |
| Distributor bug closure: SMS delivery status and fallback logic | #93, #94 | Complete |
| Final monitor, logging, UI consistency and accessibility fixes | #97, #98, #99, #111 | Complete |

### GitHub Final State

| Item | Final state on 11/05/2026 | PM judgement |
|---|---|---|
| Closed issues | 48 closed product/bug/documentation issues | Strong delivery traceability |
| Open issues | #84 demo link, #90 guardrails/rate-limit showcase tracker | Administrative follow-up; not blocking product readiness |
| Latest production PR | #115 `Bugs distributor` | Merged |
| CI for latest PR | Backend: success; Frontend: success | Submission-ready |
| Final bug scope | SMS delivery status, fallback logic, email status mismatch, polling, monitor planned platforms | Resolved |
| Demo URL | https://emergency.solareclipse.observer/ | Ready for reviewer access |

### Production-Ready Acceptance

| Capability | Acceptance status |
|---|---|
| Operator can create alerts from text or voice input | Ready |
| AI draft can be reviewed before dispatch | Ready |
| Translation and confidence review are available | Ready |
| Dispatch supports Email, SMS and Telegram | Ready |
| Failed delivery can trigger retry/fallback behavior | Ready |
| Monitor dashboard shows operational status without fake data | Ready |
| Admin can manage recipients with CSV/data-quality controls | Ready |
| Auth, role visibility and account recovery are implemented | Ready |
| Audit logging and traceability exist for review | Ready |
| Documentation supports PM/mentor handoff | Ready |

### Final Submission Checklist

| Checklist item | Evidence | Status |
|---|---|---|
| Product solves the original problem: fast, consistent emergency communication | Drafter → Translation → Review → Dispatch → Monitor flow | Ready |
| MVP requirements are implemented | `/api/alert`, draft generation, preview, email delivery, logging | Ready |
| Product expanded beyond MVP into full workflow | Next.js app, LangGraph, history, admin, monitor, SMS/Telegram, voice | Ready |
| Human review exists before critical dispatch | Review and confirmation workflow | Ready |
| Multi-language support exists | Translator agent and confidence review | Ready |
| Multi-channel delivery exists | Email, SMS, Telegram | Ready |
| Delivery reliability is handled | Retry/fallback graph and distributor fixes | Ready |
| Delivery status accuracy is handled | PR #115 and issues #93/#94 | Ready |
| Observability exists | Monitor dashboard, SLA/fallback metrics, recent events, audit logs | Ready |
| Admin data quality is controlled | Recipient admin, CSV validation, duplicate handling, row limit | Ready |
| Auth and role visibility are controlled | Login/signup/logout, Google auth, reset password, viewer filtering | Ready |
| Voice-to-draft is available | Voice recorder, backend transcription, safe upload cleanup | Ready |
| CI evidence exists | PR #115 backend/frontend checks passed | Ready |
| Final docs are present | PRD, WORKLOG, JOURNAL, README/project docs | Ready |
| Final GitHub hygiene is documented | #84/#90 identified as non-blocking admin/showcase issues | Ready with follow-up |

### Project Judgement

Flare is a strong final submission because it demonstrates both product execution and engineering maturity. It does not stop at a prototype LLM endpoint; it delivers a complete emergency-operations workflow with operator UX, database-backed recipients, multi-channel dispatch, monitoring, safety controls, role-aware access, auditability, and final CI validation.

From a PM/reviewer perspective, the project is ready to present as a production-grade demo. The only remaining GitHub housekeeping items are administrative: keep #84 open as the submitted demo link thread if required by the coach, and either close #90 as implemented by the guardrail/rate-limit work or convert it into a showcase note.

### Final Product Position

Flare is ready as a production-grade demo for emergency communication operations. The remaining work after demo is not core completion work; it is future scaling and enterprise hardening, such as deeper acknowledgement analytics, queue-based dispatch at larger recipient volume, procurement-specific compliance review, and provider-specific throughput tuning.

---

## 1. Overview

The Automated Multi‑Agent Multi‑Channel Emergency Communication System enables school administrators to draft, approve, and dispatch a single, auditable emergency message to parents and staff across multiple channels (SMS, Email, Telegram, Push/App, Website) within defined SLA targets.

Goals (high level): reduce activation‑to‑send latency to ≤60s, achieve ≥95% reach within 15 minutes for pilot populations, and provide auditable, translation‑safe templated messages with clear escalation rules.

## 2. Problem Reference

- Current state: staff spend 30–45 minutes preparing and sending notifications across channels; messages often differ by channel and ~20% of parents do not receive timely information.
- Safety impact: delayed or inconsistent messages increase confusion and can worsen emergency outcomes.
- Need: a reliable, low‑latency, auditable system that produces one consistent message per event and proves reach.

## 3. Users

- Primary: School Administrator / Communications Officer — composes, approves, and sends emergency messages.
- Secondary: IT / System Operator — configures channels, manages integrations, and supports operations.
- Recipients: Parents / Guardians — receive messages on preferred channels; assumed prior consent for emergency notifications.

## 4. Objectives & Success Metrics

### MVP Success Metrics

- Draft generation latency: median < 20s
- Admin can preview generated message before send
- Successful email delivery via SendGrid
- /api/alert returns valid generated message
- Basic logging recorded for each alert

### Future Pilot Metrics

- Activation → first-send latency: median ≤ 60s
- Reach: ≥95% within 15 minutes
- Cross-language semantic alignment > 90%
- Delivery failure rate < 5%
- Time to detect provider outage < 5 minutes

## 5. MVP Definition

### In Scope

- LLM Drafter with templates and severity taxonomy
- Admin preview of generated message
- Send message via Email (SendGrid only)
- POST /api/alert endpoint for alert generation
- Simple UI (Streamlit)
- Basic logging

### Out of Scope

- Multi-channel delivery (SMS, Telegram, Push)
- Translator agent and back-translation QA
- Escalation rules and monitoring dashboard
- RBAC, compliance systems, audit exports
- Advanced orchestration (multi-agent pipeline)

## 6. User Flow (MVP)

1. Admin inputs incident type, severity, and details
2. System calls Drafter agent to generate message
3. Admin reviews generated message
4. Admin clicks "Send"
5. System sends message via SendGrid email

## 7. API (MVP)

Endpoint: POST /api/alert

Purpose: Generates a draft message for admin review. Sending is triggered only after explicit admin confirmation.

Response:
{
"message": "Generated emergency message"
}

## 8. Full Product Vision

The product combines an LLM‑assisted drafting agent (with deterministic templates and guardrails), a translator agent with back‑translation QA, and a low‑latency orchestration layer that parallelizes translation and channel dispatch. Built‑in adapters for SMS, Telegram, and SendGrid email allow fast pilot setup. Real‑time monitoring surfaces delivery matrices and triggers automated escalation rules if reach thresholds are not met.

Key design principles:

- Deterministic safety: templates, severity taxonomy, required fields, and back‑translation checks.
- Low latency: parallel orchestration of drafting, translation and dispatch.
- Auditability: immutable logs and timestamped events for after‑action review.
- Easy pilot onboarding: schools can start using the system via CSV upload without requiring full SIS integration, enabling faster adoption and reducing procurement delays.

## 9. Full-System Features & Requirements

Each core feature below includes short, testable acceptance criteria.

1. LLM Drafter + Safety Guardrails

- Requirements: template library, severity taxonomy (Low/Medium/High/Critical), prompt engineering that enforces required fields, preview UI with generated message preview and required-field validation.
- Acceptance: generates a preview within 20s for a single message; in the full system, channel-specific previews are supported; blocks send if required fields missing; human preview required for High/Critical severity (configurable override policy).

2. Channel Adapters & Orchestration

- Requirements: out‑of‑box adapters for SMS, SendGrid email, Telegram, and push notifications; orchestration engine (e.g., LangGraph or equivalent) to parallelize flows; per‑channel retries with exponential backoff and rate‑limit handling.
- Acceptance: activation→first‑send ≤60s under pilot load; per‑channel timestamps and success/failure statuses recorded for every recipient.

3. Translator Agent & QA

- Requirements: automated translation pipeline (LLM + optional specialist translation API), back‑translation check, confidence scoring, store original + translations, flag low‑confidence translations.
- Acceptance: back‑translation confidence median ≥ 0.9 on pilot dataset; low‑confidence flag created when score < 0.85; human review workflow available.

4. Delivery Matrix, Monitoring & Escalation

- Requirements: real‑time dashboard showing delivered/failed/ack metrics by channel, rule engine: if reach <95% at 15m → escalate to alternate channels (configurable order) and notify Ops.
- Acceptance: alert triggers and automated escalation run successfully in a simulated failure test run.

5. Auditing, Security & Compliance

- Requirements: immutable audit logs with per‑event timestamps, RBAC for admin operations, encryption at rest/in transit, configurable retention (default 30 days), minimal PII in logs (hashed where possible).
- Acceptance: RBAC enforced in admin UI; exports produce anonymized audit logs on demand.

## 10. Technical Considerations / Assumptions

These reflect the intended production architecture; the MVP will implement only the minimum subset needed for drafting and email delivery.

- Orchestration: use a flow engine (LangGraph or equivalent) to model parallel flows and retries.
- Message queue / workers: background workers (Redis / Celery, or managed alternatives) to scale dispatch and retries.
- Datastore: relational DB (Postgres) for recipients, templates, and audit events; object store for exports.
- Providers: SMS gateway, SendGrid for email, Telegram Bot API; translation via LLM plus optional dedicated translation API.
- Rate limits: assume per‑provider rate limits — implement per‑provider rate‑limiters and batch throttling; pilot will validate actual throughput.
- Security & compliance: assume school districts require basic data protection controls (RBAC, encryption, audit exports); design for procurement review.
- Operational assumptions: recipients have given prior consent for emergency contact; pilot schools will provide CSV with valid contact channels.

## 11. Risks & Dependencies

- Translation fidelity: mitigated by back‑translation QA and human review for high severity.
- Provider outages or throttling (SMS / Telegram / SendGrid): mitigation — health checks, retries, channel fallback, and alerting runbooks.
- False activations: mitigation — confirmation flows, severity taxonomy, and quick‑approve policies.
- Data quality (bad CSVs): strict CSV validation, dry‑run mode, dedupe rules, and admin confirmations for large sends.
- Procurement & legal review delays: mitigation — pilot SKU and clear exportable audit artifacts to accelerate procurement.
- Scalability unknowns: pilot to validate end‑to‑end latency and throughput; capacity planning after pilot.
