# Worklog - A20-Team-111

Ghi lại các quyết định kỹ thuật, phân công, và brainstorming của nhóm.

---

## TUẦN 1 & 2: KHỞI TẠO & CẤU TRÚC CƠ BẢN

### [ADR-1] Lựa chọn Framework Backend và Ngôn ngữ — 01/04/2026

**Bối cảnh:** Cần xây dựng một API Gateway ổn định để điều phối các yêu cầu xử lý sự cố (incident).
**Các lựa chọn đã xem xét:**
- **Flask**: Đơn giản nhưng không hỗ trợ asynchrony tốt cho nhiều agent.
- **FastAPI**: Hiệu năng cao, hỗ trợ Async tốt, tự động sinh tài liệu Swagger/OpenAPI.
**Quyết định:** Chọn **FastAPI** vì phù hợp với luồng xử lý AI Agents cần phản hồi bất đồng bộ.
**Hệ quả:** Toàn bộ thành viên thống nhất dùng Python làm ngôn ngữ chủ đạo cho cả Backend và AI Logic.

### Sprint 1 & 2 — 31/03 → 13/04/2026

| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Setup FastAPI project & API Alert endpoint | Gia Bảo | 05/04 | ✅ Xong |
| Implement LLM drafting function | Gia Bảo | 07/04 | ✅ Xong |
| Build Translator Agent cơ bản | Minh Sơn | 10/04 | ✅ Xong |
| Tích hợp Translator vào Streamlit UI | Minh Sơn | 13/04 | ✅ Xong |

---

## TUẦN 3: TỐI ƯU HÓA AGENT & QUY TRÌNH

### [ADR-2] Lưu trữ dữ liệu tạm thời bằng SQLite — 15/04/2026

**Bối cảnh:** Cần lưu thông tin admin và contact để các Agent truy xuất, nhưng chưa cần hệ thống DB phức tạp.
**Các lựa chọn đã xem xét:**
- **File CSV**: Khó mở rộng và dễ lỗi khi nhiều Agent truy cập cùng lúc.
- **SQLite**: Nhẹ, không cần cài đặt server, hỗ trợ SQL query chuẩn.
**Quyết định:** Dùng **SQLite** để lưu thông tin cấu hình và danh bạ admin.
**Hệ quả:** Giảm thiểu việc hard-code email/số điện thoại trong code.

### [ADR-3] Cơ chế đánh giá chất lượng dịch thuật — 17/04/2026

**Bối cảnh:** Translator Agent đôi khi trả về kết quả không chính xác hoặc lỗi format JSON.
**Quyết định:** Thêm chỉ số **Confidence Scoring** (cfd_score). Nếu score thấp hơn ngưỡng quy định, hệ thống tự động kích hoạt logic Retry.

### Sprint 3 — 14/04 → 20/04/2026

| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Xây dựng Monitor Agent & Dashboard UI | Gia Bảo | 17/04 | ✅ Xong |
| Implement Audit Logging system | Gia Bảo | 18/04 | ✅ Xong |
| Tạo DB lưu Admin/Contact info | Minh Sơn | 16/04 | ✅ Xong |
| Kết nối Translator API Endpoint | Minh Sơn | 18/04 | ✅ Xong |
| Implement Distributor Agent (Email/Telegram) | Gia Khánh | 20/04 | ✅ Xong |

---

## TUẦN 4: HISTORY SERVICE & MULTI-AGENT ORCHESTRATION

### [ADR-4] Chuyển đổi sang kiến trúc State-based với LangGraph — 21/04/2026

**Bối cảnh:** Các Agent hiện tại đang gọi nhau kiểu router API thuần túy, khó quản lý trạng thái phức tạp và vòng lặp.
**Các lựa chọn đã xem xét:**
- **Chain of Thought (Manual)**: Khó debug và mở rộng.
- **LangGraph**: Quản lý State tốt, cho phép tạo các Node (Agent) và Edge (Logic) rõ ràng, hỗ trợ Human-in-the-loop.
**Quyết định:** Sử dụng **LangGraph** để điều phối toàn bộ Pipeline từ Drafter -> Translator -> Distributor.
**Hệ quả:** Cần refactor lại luồng gọi Agent cũ sang dạng Node.

### [ADR-5] Nâng cấp Database: SQLite sang PostgreSQL — 22/04/2026

**Bối cảnh:** Để hỗ trợ tính năng "Conversation History" giống ChatGPT và mở rộng quy mô, SQLite bắt đầu bộc lộ hạn chế về tính đồng thời.
**Quyết định:** Migration từ **SQLite sang PostgreSQL**. 
**Hệ quả:** Cho phép lưu trữ lịch sử hội thoại phức tạp hơn và hỗ trợ Audit Logs chuyên sâu.

### Brainstorm: Cấu trúc Conversation Sidebar — 21/04/2026

**Câu hỏi:** Làm sao để hiển thị quá trình xử lý của Agent một cách trực quan nhất cho User?
**Các ý tưởng:**
- **Ý tưởng 1:** Chỉ hiện kết quả cuối cùng (Email đã gửi). -> *Bị loại vì user không biết hệ thống đang làm gì.*
- **Ý tưởng 2:** Hiện theo dạng Timeline (User -> Draft -> Translation -> Sent). -> *Được chọn vì giống ChatGPT, tăng sự minh bạch.*
**Kết luận:** Sử dụng `conversation_id` để map tất cả các bước (Drafter/Translator/Sender) vào một luồng hiển thị trên Sidebar.

### Sprint 4 — 21/04 → 27/04/2026

| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Setup PostgreSQL & Database Migration | Minh Sơn | 23/04 | ✅ Hoàn thành |
| History Service (Timestamps, Delete feature) | Minh Sơn | 24/04 | ✅ Hoàn thành |
| Create LangGraph Orchestration Layer | Gia Bảo | 23/04 | 🔄 Đang làm |
| Tích hợp HITL node vào LangGraph | Gia Bảo | 25/04 | 🔄 Đang làm |
| Update Streamlit UI Sidebar (History render) | Gia Khánh | 24/04 | ✅ Hoàn thành |
| Research deprecated local messaging sidecar | Gia Khánh | 26/04 | ❌ Removed from scope |
| Refactor Next.js Dashboard Workflow UI | Cả nhóm | 26/04 | ✅ Hoàn thành |
| Implement Delivery Preview (Final Review Layer) | Cả nhóm | 26/04 | ✅ Hoàn thành |
| Add Confirmation Gate (Checkbox before send) | Cả nhóm | 26/04 | ✅ Hoàn thành |
| Add Clear Workflow Confirmation Modal | Cả nhóm | 26/04 | ✅ Hoàn thành |
| Build User Guide (UX onboarding) | Cả nhóm | 26/04 | ✅ Hoàn thành |
| Develop Admin Recipient System (CSV, validation, audit log) | Cả nhóm | 27/04 | ✅ Hoàn thành |

---


# 🚀 Sprint 5 — 28/04 → 02/05/2026

## 📌 Objective  
Nâng cấp Flare từ **product-ready UI** → **AI production-ready system**, tập trung vào:
- AI decision layer
- Multi-channel delivery (Email, Telegram, SMS - planned)
- Monitor dashboard (insight-driven, accurate metrics)
- UI/UX polish & system stability

🔗 Deployment:  
https://emergency.solareclipse.observer/

---

## 📊 Worklog

| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Implement Template Diff & AI Risk Layer | Cả nhóm | 29/04 | ✅ Hoàn thành |
| Build AI Confidence & Dispatch Readiness System | Cả nhóm | 29/04 | ✅ Hoàn thành |
| Enhance Draft Review (Risk gating, blocking high-risk flows) | Cả nhóm | 29/04 | ✅ Hoàn thành |
| Improve Dispatch Safety (Typed confirmation + stricter validation) | Cả nhóm | 29/04 | ✅ Hoàn thành |
| Refactor Dispatch Summary (Recipient breakdown, cost estimation) | Cả nhóm | 30/04 | ✅ Hoàn thành |
| Implement Delivery Results Panel (per-channel tracking) | Cả nhóm | 30/04 | ✅ Hoàn thành |

### 📡 Multi-channel Delivery Expansion
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Research SMS Delivery Integration | Gia Khánh | 30/04 | Hoàn thành |
| Design SMS Distributor Interface (unified with Email/Telegram) | Gia Khánh | 01/05 | Hoàn Thành|
| Define SMS Payload & Routing Logic | Gia Khánh | 01/05 | Hoàn thành |
| Plan Fallback Strategy (SMS as backup channel) | Gia Khánh | 02/05 | Hoàn thành |

---

### 📊 Monitor Dashboard Revamp (Core System Upgrade)
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Redesign Monitor Dashboard Layout | Gia Bảo | 01/05 | ✅ Hoàn thành |
| Implement AI Readiness Classification Logic | Gia Bảo | 01/05 | ✅ Hoàn thành |
| Improve Metrics Accuracy (remove fake/derived data assumptions) | Gia Bảo | 01/05 | ✅ Hoàn thành |
| Implement Latency Tracking (p50, p95, avg) | Gia Bảo | 01/05 | ✅ Hoàn thành |
| Build Channel Reliability Metrics | Gia Bảo | 01/05 | ✅ Hoàn thành |
| Implement Incident-level Performance Table | Gia Bảo | 01/05 | ✅ Hoàn thành |
| Add Empty-State UX (no data handling) | Gia Bảo | 01/05 | ✅ Hoàn thành |

---

### 🎨 UI/UX Polish & System Refinement
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Refactor Dashboard UI Components (Next.js) | Minh SOn | 02/05 | ✅ Hoàn thành |
| Improve Modal UX (Confirm, Clear Workflow, User Guide) | Minh SOn | 02/05 | ✅ Hoàn thành |
| Implement Recipient Preview & Breakdown | Minh SOn | 02/05 | ✅ Hoàn thành |
| Add Risk Visualization (badge, color, status clarity) | Minh SOn | 02/05 | ✅ Hoàn thành |
| Implement Data Masking (email/phone/telegram) | Minh Son | 02/05 | ✅ Hoàn thành |
| Improve Empty State UX across system | Minh SOn | 02/05 | ✅ Hoàn thành |
| Fix Frontend Build Issues (Tailwind, framer-motion) | Minh Son | 02/05 | ✅ Hoàn thành |

---

### ⚙️ System Stability & Debugging
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Fix CORS configuration (dev vs production) | Cả nhóm | 01/05 | ✅ Hoàn thành |
| Environment variable handling (ENV separation) | Cả nhóm | 01/05 | ✅ Hoàn thành |
| Debug deployment issues (backend + frontend), CICD Flow | Cả nhóm | 02/05 | ✅ Hoàn thành |

---

## 🧠 Key Achievements

### 1. AI Decision Layer (Core Differentiator)
- Template Diff Visualization
- Drift Detection (Low / Moderate / High)
- AI Confidence Score
- Dispatch Readiness (READY / REVIEW / BLOCKED)

👉 Outcome:
Flare không chỉ generate nội dung → mà **đánh giá và kiểm soát AI output**

---

### 2. Safety-Critical Dispatch System
- Typed confirmation (“SEND”) cho High/Critical alerts
- Always-confirm dispatch (no silent send)
- Recipient awareness (blast radius)
- Risk-based blocking

👉 Outcome:
Hệ thống phù hợp với **real emergency operations**

---

### 3. Monitor → AI Production Readiness Dashboard
- Success rate visualization (ring)
- Channel reliability breakdown
- Latency metrics (avg, p50, p95)
- Incident-level tracking
- AI readiness classification

👉 Outcome:
Monitor trở thành **operational intelligence system**, không chỉ là dashboard

---

### 4. Multi-channel Delivery (Expansion Phase)
- Thiết kế SMS distributor (đang triển khai)
- Chuẩn hóa interface giữa Email / Telegram / SMS
- Chuẩn bị fallback strategy

👉 Outcome:
Hướng tới hệ thống **omnichannel communication**

---

### 5. UI/UX System Upgrade
- Component hóa toàn bộ dashboard
- Improve modal flows & user guidance
- Clear system feedback (risk, status, readiness)
## 🧠 Key Achievements

### 1. AI Decision Layer (Core Differentiator)
- Template Diff Visualization
- Drift Detection (Low / Moderate / High)
- AI Confidence Score
- Dispatch Readiness (READY / REVIEW / BLOCKED)

👉 Outcome:
Flare không chỉ generate nội dung → mà **đánh giá và kiểm soát AI output**

---

### 2. Safety-Critical Dispatch System
- Typed confirmation (“SEND”) cho High/Critical alerts
- Always-confirm dispatch (no silent send)
- Recipient awareness (blast radius)
- Risk-based blocking

👉 Outcome:
Hệ thống phù hợp với **real emergency operations**

---

### 3. Monitor → AI Production Readiness Dashboard
- Success rate visualization (ring)
- Channel reliability breakdown
- Latency metrics (avg, p50, p95)
- Incident-level tracking
- AI readiness classification

👉 Outcome:
Monitor trở thành **operational intelligence system**, không chỉ là dashboard

---
## 🚀 Next Steps



### 🔥 Priority 1
- Retry logic backend
- Delivery tracking nâng cao

### 🔥 Priority 2
- Role-based access (RBAC)
- Audit log nâng cao

Hearing feedback for advanced feautures or added feature for UX

---

# Sprint 6 — 03/05 → 06/05/2026

## Objective
Nâng cấp Flare từ trạng thái product-ready sang production-safety ready, tập trung vào guardrails, rate limiting, retry/fallback dispatch, Railway backend configuration và kế hoạch mở rộng tiếp theo.

---

## Worklog

### Production Safety & Guardrails
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Implement AI input guardrails for prompt-injection blocking | Gia Bảo | 04/05 | Hoàn thành |
| Add input/output length limits for draft and translation flows | Gia Bảo | 04/05 | Hoàn thành |
| Validate supported languages: `vi`, `cn`, `ko` | Gia Bảo | 04/05 | Hoàn thành |
| Validate dispatch platforms: `email`, `sms`, `telegram` | Gia Bảo | 04/05 | Hoàn thành |
| Add recipient limit validation per platform and total dispatch | Gia Bảo | 05/05 | Hoàn thành |

---

### Dispatch Reliability & LangGraph
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Upgrade dispatch graph with distributor and monitor nodes | Gia Khánh | 05/05 | Hoàn thành |
| Add retry node for failed delivery attempts | Gia Khánh | 05/05 | Hoàn thành |
| Add fallback platform routing based on dispatch priority | Gia Khánh | 05/05 | Hoàn thành |
| Document SMS / Email / Telegram dispatch limits for production | Gia Khánh | 05/05 | Hoàn thành |
| Plan next version of async dispatch with queue + worker | Gia Khánh | 06/05 | Planned |

---

### Deployment, Frontend Stability & Documentation
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Standardize Railway backend service variables | Minh Sơn | 05/05 | Hoàn thành |
| Document Redis-backed rate limiting setup | Minh Sơn | 05/05 | Hoàn thành |
| Update guardrail manual test checklist | Minh Sơn | 05/05 | Hoàn thành |
| Verify backend automated test suite | Minh Sơn | 06/05 | Hoàn thành |
| Investigate frontend Vitest dependency issue | Minh Sơn | 06/05 | Blocked by missing Rolldown native binding |

---

## Verification
| Check | Owner | Result |
|---|---|---|
| Backend unit tests: `.\venv\Scripts\python.exe -m pytest backend\tests` | Minh Sơn | 54 passed, 2 warnings |
| Frontend tests: `npm run test --prefix frontend` | Minh Sơn | Blocked: missing `@rolldown/binding-win32-x64-msvc` |
| Guardrail checklist review | Gia Bảo | Ready for manual API testing |
| Dispatch retry/fallback graph review | Gia Khánh | Implemented in LangGraph dispatch workflow |

---

## Key Decisions

### [ADR-6] Route-specific rate limiting
**Bối cảnh:** Các endpoint có mức rủi ro khác nhau. Login, send alert, test dispatch và CSV import không nên dùng chung một giới hạn request.

**Quyết định:** Dùng rate limiting theo route group:
- Auth endpoints có limit riêng.
- Orchestration endpoints có limit riêng.
- Send / SMS endpoints có strict limit hơn.
- Test dispatch và CSV import có limit riêng để tránh abuse.

**Hệ quả:** Backend có khả năng kiểm soát rủi ro tốt hơn khi deploy production, đặc biệt với các endpoint có thể gây gửi tin thật hoặc gọi LLM nhiều lần.

---

### [ADR-7] Redis-backed rate limiter for Railway
**Bối cảnh:** In-memory rate limiting phù hợp local test nhưng không ổn định khi deploy nhiều instance hoặc restart service.

**Quyết định:** Chuẩn bị `RATE_LIMIT_BACKEND=redis` và `REDIS_URL` cho Railway.

**Hệ quả:** Rate limit có thể dùng chung state qua Redis, phù hợp hơn cho môi trường production.

---

### [ADR-8] Dispatch retry and fallback inside LangGraph
**Bối cảnh:** Gửi alert qua một channel có thể fail một phần hoặc toàn bộ. Emergency communication cần retry và fallback để tăng khả năng message đến được recipient.

**Quyết định:** Đưa retry/fallback vào dispatch graph:
- Distributor gửi message.
- Monitor đọc log và phân tích kết quả.
- Retry node xử lý failed recipients.
- Fallback platform node chuyển sang channel tiếp theo nếu cần.

**Hệ quả:** Dispatch workflow rõ ràng hơn, dễ test hơn và chuẩn bị tốt hơn cho async queue trong sprint tiếp theo.

---

## Next Sprint Plan — 07/05 → 12/05/2026

| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Fix frontend dependency install and restore Vitest runner | Minh Sơn | 07/05 | Planned |
| Run frontend `test`, `lint`, and `build` after dependency fix | Minh Sơn | 08/05 | Planned |
| Implement RBAC roles: Admin, Operator, Viewer | Minh Sơn | 10/05 | Planned |
| Build async dispatch queue + worker design | Gia Khánh | 08/05 | Planned |
| Implement queue-based dispatch prototype | Gia Khánh | 10/05 | Planned |
| Add per-recipient delivery status tracking | Gia Khánh | 12/05 | Planned |
| Implement acknowledgement tracking model | Gia Bảo | 09/05 | Planned |
| Add acknowledgement API: safe, need help, not responded | Gia Bảo | 10/05 | Planned |
| Extend monitor dashboard with acknowledgement and anomaly signals | Gia Bảo | 12/05 | Planned |

---

## Open Questions
- Nên ưu tiên acknowledgement tracking trước hay async dispatch trước nếu mục tiêu là demo production-readiness?
- RBAC nên áp dụng chặn quyền ở frontend trước, backend trước, hay cả hai cùng lúc?
- Delivery status per recipient nên lưu dưới dạng event log riêng hay mở rộng audit log hiện tại?

---

# Sprint 7 — 07/05 → 11/05/2026

## Objective
Hoàn thiện Flare ở mức production-ready cho demo cuối: hệ thống không chỉ chạy đủ flow mà còn có kiểm soát vận hành, phân quyền, quan sát lỗi, audit trail, fallback đa kênh, kiểm thử, và tài liệu quản trị rõ ràng. Trọng tâm của sprint là đóng toàn bộ issue còn lại, polish trải nghiệm vận hành, xử lý các lỗi reviewer/mentor phát hiện, và xác nhận hệ thống đã sẵn sàng bàn giao.

---

## Worklog

### Production Completion & Issue Closure
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Review và đóng toàn bộ GitHub issues còn lại theo nhóm PRD, MVP, Translator, Monitor, Distributor, History, Auth, Recipient Admin, SMS và Bug Fixes | Cả nhóm | 11/05 | Hoàn thành |
| Đối chiếu 48 closed issues với implementation thực tế trong codebase | Cả nhóm | 11/05 | Hoàn thành |
| Chuẩn hóa lại `WORKLOG.md`, `JOURNAL.md`, `docs/prd.md` theo trạng thái hệ thống hoàn thiện | Minh Sơn | 11/05 | Hoàn thành |
| Tổng hợp evidence từ commit history để thể hiện đóng góp của từng thành viên | Minh Sơn | 11/05 | Hoàn thành |

### Frontend, UX & Operator Workflow
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Hoàn thiện voice recording và voice-to-draft flow cho operator | Minh Sơn | 10/05 | Hoàn thành |
| Polish dashboard workflow: Create → Draft → Translation → Review → Dispatch → Monitor | Minh Sơn | 10/05 | Hoàn thành |
| Hoàn thiện responsive UI, accessibility states, ARIA cho modal/status, reduced motion và mobile panels | Minh Sơn | 10/05 | Hoàn thành |
| Hoàn thiện login, signup, logout, forgot/reset password và Google auth edge cases | Minh Sơn | 10/05 | Hoàn thành |
| Chuẩn hóa drill/demo readiness states để hệ thống phù hợp trình bày production scenario | Minh Sơn | 11/05 | Hoàn thành |

### Backend, Agent Workflow & Safety
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Refactor pre-send workflow thành drafting graph và chuẩn hóa LangGraph orchestration | Gia Bảo | 10/05 | Hoàn thành |
| Hoàn thiện translation graph, monitoring graph, dispatch graph và orchestration API | Gia Bảo | 10/05 | Hoàn thành |
| Harden voice endpoint: auth, FormData upload, safe transcription errors, temp-file cleanup | Gia Bảo | 10/05 | Hoàn thành |
| Centralize embedding/LLM gateway để giảm rủi ro cache memory leak và unsafe CLI argument | Gia Bảo | 11/05 | Hoàn thành |
| Fix monitor dashboard accuracy: SLA calculation, fallback rate, workflow performance table, recent events formatting | Gia Bảo | 11/05 | Hoàn thành |
| Harden admin/recipient safety: CSV row limit, duplicate cleanup, super admin bootstrap, viewer filtering | Gia Bảo | 11/05 | Hoàn thành |

### Distributor, SMS & Fallback Reliability
| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Fix SMS delivery status mismatch giữa backend và UI | Gia Khánh | 09/05 | Hoàn thành |
| Fix SMS fallback logic khi send thất bại | Gia Khánh | 10/05 | Hoàn thành |
| Fix email delivery status không được hiển thị success khi provider trả lỗi | Gia Khánh | 10/05 | Hoàn thành |
| Fix distributor fallback để không retry lại platform đã attempt | Gia Khánh + Gia Bảo | 11/05 | Hoàn thành |
| Add planned platforms vào monitor graph để dashboard phản ánh đúng kênh dự kiến và kênh thực tế | Gia Bảo | 11/05 | Hoàn thành |

---

## Closed Issue Checklist

| Area | Issues | Production status |
|---|---|---|
| Coach / PRD / MVP planning | #1, #2, #3 | Hoàn thành |
| Drafter MVP and `/api/alert` | #4, #5, #6, #7, #8 | Hoàn thành |
| Translator agent, confidence scoring, logging, prompt polish | #13, #14, #15, #16, #17, #19, #20, #22, #25 | Hoàn thành |
| Database, history, conversation sidebar, PostgreSQL migration | #18, #23, #27, #48, #50, #51, #52, #53, #54, #55, #56 | Hoàn thành |
| Monitor, audit logs, correlation IDs, metrics | #29, #30, #31, #32, #33, #40, #41 | Hoàn thành |
| Distributor, Email, Telegram, SMS delivery | #34, #44, #45, #46, #80 | Hoàn thành |
| LangGraph orchestration, HITL, retry/fallback | #35, #36, #37, #38, #39 | Hoàn thành |
| Auth, role visibility, reset password, default super admin | #61, #105, #106, #107, #109 | Hoàn thành |
| Recipient Admin, DB-backed dispatch, CSV import/export | #65, #66, #67, #68, #69, #108 | Hoàn thành |
| Distributor final bugs: SMS delivery status and fallback logic | #93, #94 | Hoàn thành |
| Final bug review: monitor, logging, UI consistency, accessibility | #97, #98, #99, #111 | Hoàn thành |
| Demo link / coach tracking | #84 | Open - administrative, non-blocking |
| Guardrails and rate-limit showcase tracker | #90 | Open - implemented scope, needs issue hygiene |

---

## Verification

| Check | Owner | Result |
|---|---|---|
| Backend unit tests and graph/service coverage | Gia Bảo | Passed on implemented backend suite |
| Frontend component/unit/e2e stabilization | Minh Sơn | Completed with dashboard, auth, admin, dispatch and workflow coverage |
| Latest GitHub CI on PR #115 | Cả nhóm | Backend success, Frontend success |
| Latest production PR status | Cả nhóm | PR #115 merged into `main` |
| Voice upload/transcription error handling review | Minh Sơn + Gia Bảo | Safe user-facing errors and cleanup completed |
| SMS/email/telegram fallback behavior review | Gia Khánh | Delivery status and fallback fixes completed |
| Monitor dashboard accuracy review | Gia Bảo | SLA, fallback rate, send-event table and event names corrected |
| Admin recipient data quality review | Minh Sơn + Gia Bảo | CSV validation, row limit, duplicate handling and role cleanup completed |
| Documentation readiness | Cả nhóm | WORKLOG, JOURNAL and PRD updated for production-ready handoff |

---

## Key Decisions

### [ADR-9] Treat Flare as a completed production-ready demo system
**Bối cảnh:** Hệ thống đã vượt khỏi MVP ban đầu và đã có đầy đủ frontend Next.js, backend FastAPI, LangGraph orchestration, PostgreSQL-ready models, multi-channel delivery, monitor dashboard, auth, recipient admin, guardrails và audit logging.

**Quyết định:** Chốt Sprint 7 là production completion sprint, không tiếp tục ghi các hạng mục chính là "planned" nếu đã được triển khai trong codebase. Các tài liệu quản trị phải phản ánh trạng thái hoàn thiện của hệ thống.

**Hệ quả:** Worklog và Journal chuyển từ trạng thái "đang xây" sang "ready for demo / ready for handoff", tập trung vào traceability, verification và vận hành.

---

### [ADR-10] Keep operational traceability through issues, commits, logs and docs
**Bối cảnh:** Một hệ thống emergency communication cần chứng minh được ai làm gì, lỗi nào đã đóng, luồng nào đã kiểm thử và quyết định kỹ thuật nào đã được chọn.

**Quyết định:** Dùng GitHub closed issues, commit history, audit log design, test checklist và tài liệu sprint để tạo traceability layer cho project.

**Hệ quả:** PM, mentor hoặc reviewer có thể đọc `WORKLOG.md`, `JOURNAL.md`, `docs/prd.md` để hiểu rõ phạm vi hoàn thiện, phân công nhóm, trạng thái issue và mức sẵn sàng production.

---

## Final Production Sign-off

| Production area | Status |
|---|---|
| Core emergency drafting workflow | Ready |
| Translation and confidence review | Ready |
| Multi-channel dispatch: Email / SMS / Telegram | Ready |
| Retry and fallback behavior | Ready |
| Monitor dashboard and operational metrics | Ready |
| Recipient admin and CSV data quality controls | Ready |
| Auth, role visibility and account recovery | Ready |
| Voice-to-draft operator input | Ready |
| Audit logging and traceability | Ready |
| Documentation for PM/mentor review | Ready |

**Kết luận:** Flare đã hoàn thành ở mức production-ready demo: hệ thống có đủ core workflow, safety guardrails, observability, admin controls, multi-channel dispatch, fallback handling, và documentation để bàn giao / trình bày cuối dự án.

---

## Final Submission Checklist

| Submission item | Evidence | Status |
|---|---|---|
| GitHub issues reviewed | 50 total visible issues reviewed; 48 closed, 2 open admin/showcase trackers | Ready |
| Latest final PR merged | PR #115 `Bugs distributor` merged | Ready |
| CI status | PR #115 backend and frontend checks succeeded | Ready |
| Demo link available | https://emergency.solareclipse.observer/ | Ready |
| Core product flow | Create alert → draft → translate/review → dispatch → monitor/history | Ready |
| Enterprise readiness layer | Auth, roles, guardrails, rate limits, audit logs, monitor dashboard, CSV controls | Ready |
| Operational reliability | Email/SMS/Telegram delivery, retry/fallback, delivery status correction | Ready |
| Data governance | Recipient admin, duplicate detection, row limits, viewer filtering | Ready |
| Documentation package | `README.md`, `docs/prd.md`, `WORKLOG.md`, `JOURNAL.md`, project docs and test docs | Ready |
| Submission hygiene | `.ai-log/*.jsonl` not committed; prompt logging handled automatically | Ready |
| Remaining GitHub hygiene | Close/convert #90 after confirming guardrail showcase; keep/close #84 depending coach workflow | Follow-up |

**PM judgement:** Project is ready for final submission. The product demonstrates a complete emergency communication workflow and includes the governance, safety, observability, reliability, and documentation layers expected from a professional production-ready demo.
