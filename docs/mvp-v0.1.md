# MVP Canvas — v0.1

[1] Target User

- School Administrator / Communications Officer (primary)
- IT / System Operator (secondary)

[2] Job-to-be-done

- When an emergency occurs, quickly compose, approve, and send a single consistent, auditable emergency message to parents and staff.

[3] Pain point

- Manual message prep and multi-step sending takes 30–45 minutes; messages vary by channel; many recipients miss timely alerts.

[4] Current workaround

- Manual emails, ad-hoc SIS notifications, phone trees, and hand-edited CSVs; inconsistent templates and no single audit trail.

[5] Problem statement

- Admins need a low-friction system to generate safe emergency messages and dispatch them reliably by email with an audit trail and minimal setup.

[6] Core outcome

- Generate a draft (median <20s), preview and send via SendGrid with activation→first-send ≤60s and auditable events recorded.

[7] MVP features (What to build / What NOT to build)
What to build

- LLM Drafter (template-driven) with severity taxonomy and required-field guardrails.
- CSV onboarding: upload, validation, dedupe, create `recipient_group`.
- Admin UI (Streamlit): upload CSV, generate draft, preview/edit, send, and view send status.
- Backend API: `POST /api/alert`, `POST /api/alert/{draft_id}/send`, `POST /api/recipients/upload`, `GET /api/sends/{id}/status`.
- SendGrid adapter (email only).
- Immutable audit logging and basic admin auth.

What NOT to build

- Any channel except SendGrid email (no SMS/push/voice).
- Translation or back-translation QA.
- SIS integrations, two-way replies, escalation engine, or advanced RBAC.

[8] Validation metric

- Draft generation latency: median <20s.
- Activation→first-send: ≤60s.
- Pilot delivery: ≥95% recipients receive email within 15 minutes (pilot target).
- End-to-end success: CSV upload → generate → send → `GET /api/sends/{id}/status` shows sent count = imported count minus valid failures; audit events recorded.
