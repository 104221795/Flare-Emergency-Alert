# Weekly Journal

Ghi lại hành trình xây dựng sản phẩm mỗi tuần — những gì đã làm, học được gì, AI giúp như thế nào.

> **Cập nhật mỗi cuối tuần** (trước khi tạo PR). Không cần dài, chỉ cần thật.

---

## Template

```markdown
## Tuần 1 — 03/04/2026

**Thành viên:** Trương Minh Sơn, Bùi Trần Gia Bảo, Lại Gia Khánh

## Đã làm
- Lập thành công nhóm mới (Swap Team)
- Chốt đề tài AI20K-050 (Truyền thông khẩn cấp)
- Clone Github Repository
### Khó nhất tuần này,
- Chốt thành viên nhóm

### AI tool đã dùng
| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| Claude Code | | |

### Học được
-

### Nếu làm lại, sẽ làm khác
-

### Kế hoạch tuần tới
- Project Brief: User persona, problem statement, competitor analysis
- User Stories
- Draft Functional Requirement


---

### Tuần 2 — 10/04/2026

**Thành viên:** Trương Minh Sơn, Bùi Trần Gia Bảo, Lại Gia Khánh 

#### Đã làm
- Hoàn thành PRD
- Hoàn thành MVPv1
- Vẽ Architecture Diagram cho 4 Agent Flow 
- Thử nghiệm: Chạy Drafter Agent trên local 

#### Khó nhất tuần này
- Xác định Flow của 4 Agent để vẽ architecture diagram

#### AI tool đã dùng
| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| Github Copilot | Brainstorming PRD, MVP | Sử dụng tool như một công cụ hỗ trợ cho giai đoạn brainstorming and planning |
| Gemini | Hỗ trợ vẽ architecture | Chuyển từ hình ảnh vẽ tay sang sơ đồ bản mềm |

#### Học được
- Hiểu được sự quan trọng của quá trình brainstorming để dễ dàng thực hiện quá trình dev về sau
- Hiểu được cách sử dụng Agent với các State chặt chẽ và logic.

#### Nếu làm lại, sẽ làm khác
- Tìm hiểu rõ input, output và requirements để thuận tiện hơn trong quá trình xây technical docs.
- Log tất cả tool call ra file ngay từ đầu để debug dễ hơn.

#### Kế hoạch tuần tới
- Chỉnh sửa architecture diagram và technical documents theo feedback của coach
- Hoàn thiện MVP
- Phát triển Translator Agent

### Tuần 3 — 18/04/2026

**Thành viên:** Trương Minh Sơn, Bùi Trần Gia Bảo, Lại Gia Khánh 

#### Đã làm
- Thực hiện tối ưu confidence score - translation
- Tạo branch monitor + branch 
- Vthực hiện các fallback - 3 model 1 local 2 cloud 
- Thử nghiệm translation - polish UI 
- Đơn giản hóa các trường input fields để có thể track emergency 
- In progress: Distributor agent + monitor agents

#### Khó nhất tuần này
- Fix lỗi json của distributor 

#### AI tool đã dùng
| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| Github Copilot | Brainstorming PRD, MVP | Sử dụng tool như một công cụ hỗ trợ cho giai đoạn brainstorming and planning |
| Gemini | Hỗ trợ vẽ architecture | Chuyển từ hình ảnh vẽ tay sang sơ đồ bản mềm |

#### Học được
- Hiểu được sự quan trọng của quá trình brainstorming để dễ dàng thực hiện quá trình dev về sau
- Hiểu được cách sử dụng Agent với các State chặt chẽ và logic.
- Hiểu được cách tối ưu Tokens và sử dụng các agent flow một cách hợp lí nhất
- Hiểu được sự đồng đều và giúp đỡ giữa các thành viên rất quan trọng

#### Nếu làm lại, sẽ làm khác
- Tìm hiểu handle backend kĩ lưỡng hơn để track lỗi 

#### Kế hoạch tuần tới
- Hoàn thành Distributor agent
- Hoàn thiện sản phẩm v1 để demo 
- Bắt đầu tạo ra các metrics để đánh giá kết quả 



### Tuần 4 - 22/04/2026

**Thành viên:** Trương Minh Sơn, Bùi Trần Gia Bảo, Lại Gia Khánh  

---

## 1. Tiến độ công việc (Status)

### ✅ Đã làm (Done)
* **Hoàn thành 4 Features chính**: Tập trung vào các tính năng cốt lõi của ứng dụng.
* **Monitoring & Logging**: Thiết lập hệ thống kiểm soát hoạt động, thực hiện đọc logs để theo dõi vận hành.
* **Conversation Sidebar**:
    * Xem lại nội dung các bài viết đã gửi.
    * Quản lý lịch sử dựa trên **ID Hashed** để đảm bảo bảo mật (Security).
* **Distributor Agent**: Chuyển đổi thành công thành một Agent có khả năng gửi thông báo qua **Email** và **Telegram**.
* **Translator Agent**: Cải thiện logic chặt chẽ hơn, bổ sung cơ chế **Retry** khi chỉ số `cfd_score` thấp.
* **UI/UX**: Thiết lập và hoàn thiện 2 trang giao diện người dùng.

### 🚧 Đang thực hiện (Doing)
* **Langgraph Integration**: Đang thực hiện kết nối các agent bằng Langgraph (thay thế cho mô hình router API hiện tại).
* **Mở rộng Distributor**: Nghiên cứu và tạo Distributor cho các kênh khác như SMS, email và Telegram.
* **Tối ưu Sidebar**: Thêm tính năng highlight nội dung và chức năng xóa lịch sử.

### ❌ Khó khăn/Bị chặn (Blocked)
* **API Restrictions**: Đang gặp hạn chế khi xin API cho phần Distributor (các kênh truyền thông đang bị giới hạn quyền truy cập).

---

## 2. Chi tiết kỹ thuật & Công cụ

### Khó nhất tuần này
* Fix lỗi logic và cấu trúc dữ liệu JSON của Distributor để đảm bảo Agent gửi tin nhắn chính xác đến các nền tảng khác nhau.

### AI tool đã dùng
| Tool | Dùng để làm gì | Kết quả |
| :--- | :--- | :--- |
| **Github Copilot** | Hỗ trợ code UI & Logic Backend | Tăng tốc độ hoàn thiện các feature và xử lý lỗi nhanh hơn |
| **Gemini** | Hỗ trợ vẽ architecture & tối ưu Prompt | Chuyển đổi sơ đồ vẽ tay sang bản mềm chuyên nghiệp |

---

## 3. Bài học & Kế hoạch

### 💡 Học được
* Hiểu sâu hơn về cách xây dựng Agent với các **State** chặt chẽ và logic điều hướng phức tạp.
* Cách tối ưu hóa lượng Token sử dụng và thiết kế luồng Agent flow hợp lý.
* Tầm quan trọng của tính đồng đội và sự hỗ trợ lẫn nhau giữa các thành viên trong giai đoạn dev nước rút.

### 🚀 Kế hoạch tuần tới
* Hoàn thành triệt để Distributor agent và tích hợp thêm kênh truyền thông mới.
* Hoàn thiện sản phẩm phiên bản V1 để chuẩn bị demo.
* Thiết lập các bộ Metrics cụ thể để đánh giá kết quả và hiệu suất của hệ thống.

---

## 4. Thông tin khác
* **Link code/demo**: [https://github.com/a20-ai-thuc-chien/A20-App-111](https://github.com/a20-ai-thuc-chien/A20-App-111)
* **Câu hỏi cho Coach**: Hiện tại nhóm chưa có câu hỏi bổ sung.


## Tuần 5 — 26/04/2026

**Thành viên:** Trương Minh Sơn, Bùi Trần Gia Bảo, Lại Gia Khánh 

---

### Đã làm
- Refactor lại UI workflow theo pipeline rõ ràng:
  Create → Draft → Edit → Review → Dispatch

- Implement Delivery Preview (final read-only message trước khi gửi)

- Chuẩn hóa UX:
  - TranslationReview = edit
  - DeliveryPreview = review
  - DispatchPanel = send

- Thiết kế lại color system:
  - Edit (gray) → Review (yellow) → Dispatch (red)

- Thêm confirmation trước khi gửi:
  - Checkbox confirm
  - Typed confirmation (“SEND”) cho alert mức cao

- Thêm modal confirm khi clear workflow

- Xây dựng User Guide cho toàn bộ flow

- Hoàn thiện Admin:
  - Recipient system
  - CSV import
  - Validation
  - Audit log

- Implement Template Diff & AI Risk Layer:
  - Drift detection (Low / Moderate / High)
  - AI Confidence
  - Dispatch Readiness (READY / REVIEW / BLOCKED)

- Improve Dispatch Safety:
  - Luôn yêu cầu confirm trước khi gửi
  - Hiển thị recipient breakdown (blast radius)

- Build Monitor Dashboard:
  - Success rate
  - Channel reliability
  - Latency (avg, p50, p95)
  - Incident-level table
  - Empty-state khi chưa có data
  

- Fix hệ thống:
  - CORS config
  - ENV handling (dev vs production)
  - Frontend build issues (Tailwind, framer-motion)
  - Update JSX format for Better UI/UX 
  - Handle better logics for backend and frontend components
  - Sử dụng conditional rendering rõ ràng (state-driven UI)
  - Tối ưu list rendering (key, mapping)
  - Chuẩn hóa layout structure (grid, card system) - Chuyển từ UI-based implementation → component-driven architecture


---

### Khó nhất tuần này
- Thiết kế UX sao cho không bị duplicate giữa edit và review
- Đồng bộ state giữa workflow, preview và dispatch
- Làm sao để AI output có thể “trust được” → phải thêm risk layer
- Monitor dashboard:
  - Không có data nhưng vẫn phải UX rõ ràng (không fake data)

---

### AI tool đã dùng

| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| ChatGPT | Thiết kế UX flow, system logic, risk layer | Định hình toàn bộ pipeline + decision layer |
| Github Copilot | Code UI (Next.js), component | Tăng tốc implement |
| Gemini | Hỗ trợ reasoning | Validate logic và flow |

---

### Học được
- UX trong hệ thống critical phải có **friction (confirm, review, block)**  
- AI không thể dùng raw output → cần **risk + control layer**  
- Monitor không nên fake data → phải **giải thích trạng thái hệ thống**  
- System design quan trọng không kém UI  

---

### Nếu làm lại, sẽ làm khác
- Thiết kế system flow + state management trước khi code UI
- Define rõ data model cho monitor từ đầu
- Tách logic dispatch sớm hơn (chuẩn bị cho async/queue)

---

### Kế hoạch tuần tới
- Implement async dispatch (queue + worker)
- Thêm retry logic
- Bắt đầu role-based access (RBAC)
- Improve monitor (alert / anomaly detection)

---

## 4. Thông tin khác
* **Link code/demo**:  
  https://github.com/a20-ai-thuc-chien/A20-App-111  

* **Link deployment (live)**:  
  https://emergency.solareclipse.observer/

* **Câu hỏi cho Coach**:  
  Hiện tại nhóm chưa có câu hỏi bổ sung.

---

## Tuần 6 — 06/05/2026

**Thành viên:** Trương Minh Sơn, Bùi Trần Gia Bảo, Lại Gia Khánh

---

### Đã làm
- Đọc lại toàn bộ project để cập nhật trạng thái hiện tại của Flare: backend FastAPI, frontend Next.js, LangGraph workflow, PostgreSQL, Railway deployment và các kênh Email / SMS / Telegram.
- Hoàn thiện lớp production safety cho backend:
  - AI input guardrails để chặn prompt injection.
  - Giới hạn độ dài input/output cho draft và translation.
  - Validate ngôn ngữ hỗ trợ: `vi`, `cn`, `ko`.
  - Validate nền tảng gửi: `email`, `sms`, `telegram`.
  - Giới hạn số lượng recipient theo từng platform và tổng hệ thống.
- Bổ sung rate limiting theo route:
  - Auth endpoints.
  - Orchestration endpoints.
  - Send / SMS endpoints.
  - Test dispatch.
  - CSV recipient import.
- Chuẩn hóa cấu hình Railway backend variables:
  - Rate limit config.
  - Redis rate limiter backend.
  - Dispatch limits.
  - Duplicate-send protection.
  - Approval-before-send requirement.
- Nâng cấp dispatch workflow bằng LangGraph:
  - Distributor node gửi qua các channel.
  - Monitor node đọc log và đánh giá delivery.
  - Retry node cho platform thất bại.
  - Fallback platform node theo thứ tự ưu tiên.
- Cập nhật guardrail test checklist để kiểm tra login JWT, prompt-injection blocking, length limits, unsupported language, invalid platform, direct-send blocking và rate limit.
- Xác nhận backend test suite hiện tại chạy được: `54 passed`, `2 warnings`.

---

### Khó nhất tuần này
- Chuyển từ một demo app sang hệ thống có guardrail rõ ràng hơn cho môi trường production.
- Kiểm soát các điều kiện nguy hiểm trước khi gửi: nội dung không an toàn, input quá dài, platform không hợp lệ, gửi trực tiếp khi chưa review, spam request hoặc repeated send.
- Đồng bộ logic giữa API, config `.env`, Railway variables, test checklist và LangGraph dispatch flow.
- Frontend test đang bị chặn do thiếu optional native dependency của Rolldown trong `node_modules`: `@rolldown/binding-win32-x64-msvc`.

---

### AI tool đã dùng

| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| Codex | Đọc toàn bộ project, kiểm tra cấu trúc backend/frontend, chạy test, cập nhật journal | Tổng hợp được trạng thái thật của project và thêm journal tuần 6 |
| ChatGPT | Brainstorm production safety, guardrail, rate limit, retry/fallback workflow | Giúp định hình các lớp kiểm soát cho hệ thống emergency |
| Github Copilot | Hỗ trợ code backend/frontend và test cases | Tăng tốc implement các route, service, component và unit test |
| Gemini | Hỗ trợ reasoning cho workflow và deployment checklist | Validate hướng triển khai guardrail và Railway config |

---

### Học được
- Một hệ thống emergency communication cần safety layer rõ ràng trước khi nghĩ đến thêm feature mới.
- Rate limiting nên được thiết kế theo route và mức độ rủi ro, không dùng một giới hạn chung cho toàn bộ API.
- Dispatch cần có retry và fallback vì gửi thành công ở một channel không đảm bảo tất cả recipient đều nhận được.
- Test checklist thủ công vẫn quan trọng bên cạnh unit test, đặc biệt với auth, rate limit, guardrail và external delivery services.
- Deployment config cần được viết rõ thành tài liệu riêng để tránh lỗi ENV giữa local và Railway.

---

### Nếu làm lại, sẽ làm khác
- Định nghĩa guardrail, rate limit và approval workflow ngay từ đầu thay vì thêm sau khi UI đã gần xong.
- Tách rõ config local/staging/production sớm hơn.
- Thiết kế dispatch graph theo async queue ngay từ đầu để tránh blocking request khi số recipient tăng.
- Chạy frontend dependency install sạch trước khi test để tránh lỗi optional dependency của npm.

---

### Kế hoạch tuần tới
- Fix frontend test environment, cài lại dependencies để khôi phục Rolldown native binding và chạy lại `npm run test`, `npm run lint`, `npm run build`.
- Tiếp tục async dispatch: queue + worker, retry tracking nâng cao, delivery status per recipient.
- Implement RBAC: Admin, Operator, Viewer.
- Bắt đầu acknowledgement tracking: "I'm safe", "Need help", Not responded.
- Mở rộng monitor dashboard: anomaly detection, delivery failure trend, incident-level response visibility.

---

### Verification
- Backend: `.\venv\Scripts\python.exe -m pytest backend\tests` -> `54 passed, 2 warnings`.
- Frontend: `npm run test --prefix frontend` chưa chạy được vì thiếu `@rolldown/binding-win32-x64-msvc` trong `node_modules`.

---

## 4. Thông tin khác
* **Link code/demo:**  
  https://github.com/a20-ai-thuc-chien/A20-App-111

* **Link deployment (live):**  
  https://emergency.solareclipse.observer/

* **Câu hỏi cho Coach:**  
  Nên ưu tiên acknowledgement tracking trước hay async dispatch trước nếu mục tiêu là demo production-readiness trong tuần tiếp theo?

---

## Tuần 7 — 11/05/2026

**Thành viên:** Trương Minh Sơn, Bùi Trần Gia Bảo, Lại Gia Khánh

---

### Đã làm
- Hoàn thiện Flare thành hệ thống production-ready demo với đầy đủ các lớp chính:
  - Frontend Next.js cho dashboard, monitor, history, admin recipients, auth và voice recording.
  - Backend FastAPI cho orchestration, auth, voice, recipients, history, monitor, SMS/test dispatch và admin management.
  - LangGraph orchestration cho drafting, translation, dispatch, monitoring, retry và fallback.
  - PostgreSQL-ready data models cho admin, recipients, conversations, messages, password reset và audit logs.
  - Multi-channel delivery qua Email, SMS và Telegram.
- Đóng và review toàn bộ 48 GitHub issues còn lại theo từng nhóm:
  - PRD / MVP / architecture.
  - Drafter API và `/api/alert`.
  - Translator agent, confidence scoring, logging và prompt polish.
  - Database, history service, conversation sidebar và PostgreSQL migration.
  - Monitor agent, audit logs, correlation IDs và metrics.
  - Distributor, Email, Telegram, SMS và fallback.
  - LangGraph orchestration, HITL, retry edges và monitor integration.
  - Auth, role visibility, reset password và default super admin.
  - Recipient admin dashboard, CSV import/export, duplicate detection và DB-backed dispatch.
  - Final bug review cho monitor, logging, responsiveness, UI consistency và accessibility.
- Hoàn thiện voice-to-draft:
  - Record audio từ frontend.
  - Upload đúng filename extension.
  - Backend transcription qua speech service.
  - Safe error handling khi transcription fail.
  - Cleanup temp file để tránh leak tài nguyên.
- Hoàn thiện production safety:
  - Guardrails cho input nguy hiểm.
  - Rate limiting theo route group.
  - Dispatch validation theo platform.
  - Recipient limit validation.
  - CSV row limit và duplicate handling.
  - Viewer chỉ xem sent messages.
  - Super admin bootstrap được kiểm soát an toàn hơn.
- Hoàn thiện monitor và observability:
  - Fix workflow performance table để hiển thị đủ send events.
  - Fix raw event names trong Recent system events.
  - Fix SLA / fallback rate calculation.
  - Add planned platforms vào monitor graph.
  - Chuẩn hóa dashboard để không hiển thị dữ liệu giả hoặc gây hiểu nhầm.
- Hoàn thiện dispatch reliability:
  - Fix SMS fallback khi send fail.
  - Fix SMS delivery status mismatch giữa backend và UI.
  - Fix email status không hiển thị success khi provider fail.
  - Fix fallback không retry lại platform đã attempt.
- Cập nhật tài liệu quản trị:
  - `WORKLOG.md`: quyết định kỹ thuật, phân công, issue checklist, verification và production sign-off.
  - `JOURNAL.md`: nhật ký triển khai W1 → W7.
  - `docs/prd.md`: trạng thái sản phẩm hiện tại, current implemented scope và production requirements.

---

### Đóng góp theo thành viên
- **Trương Minh Sơn**
  - Hoàn thiện frontend workflow, voice recorder, auth UI, reset password, dashboard UX, accessibility, responsive behavior và test stabilization.
  - Chuẩn hóa trải nghiệm operator cho demo: flow rõ ràng, trạng thái dễ hiểu, modal/confirmation phù hợp hệ thống emergency.
  - Cập nhật tài liệu quản trị để phản ánh đúng hệ thống hoàn thiện.
- **Bùi Trần Gia Bảo**
  - Hoàn thiện backend orchestration, drafting/translation/monitoring graph, voice endpoint hardening, monitor accuracy, LLM gateway/embedding safety và admin/recipient safety.
  - Xử lý các bug production-critical liên quan đến monitor, viewer visibility, super admin bootstrap, CSV limit và delivery fallback.
  - Đảm bảo hệ thống có guardrails, auditability và observability đủ tốt cho production-ready demo.
- **Lại Gia Khánh**
  - Hoàn thiện SMS delivery, SMS fallback, delivery-status correctness và distributor reliability.
  - Fix mismatch giữa backend và UI cho delivery result.
  - Đảm bảo multi-channel dispatch hoạt động đúng khi một channel thất bại.

---

### Khó nhất tuần này
- Đưa hệ thống từ trạng thái nhiều feature rời rạc thành một product flow hoàn chỉnh, có thể demo như sản phẩm thật.
- Đảm bảo các lỗi nhỏ về delivery status, monitor event, auth redirect hoặc viewer visibility không làm giảm độ tin cậy của hệ thống.
- Cân bằng giữa tốc độ hoàn thiện demo và yêu cầu production-ready: guardrails, rate limits, logging, audit trail, fallback và documentation đều phải khớp nhau.
- Map lại toàn bộ closed issues và commit evidence để tài liệu cuối cùng không chỉ nói "đã làm" mà còn có traceability rõ.

---

### AI tool đã dùng

| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| Codex | Đọc repo, đối chiếu issues/commits, chuẩn hóa tài liệu PM, viết production sign-off | Tài liệu được cập nhật theo format sprint/journal, phản ánh hệ thống đã hoàn thiện |
| ChatGPT | Brainstorm production-readiness, guardrail, monitor, fallback và PM narrative | Giúp định hình cách trình bày hệ thống như enterprise-ready product |
| GitHub Copilot | Hỗ trợ code frontend/backend và test cases | Tăng tốc xử lý component, API, service và test |
| Gemini | Hỗ trợ reasoning cho architecture, workflow và tài liệu | Validate logic triển khai và cách mô tả flow |

---

### Học được
- Một emergency communication system không chỉ cần gửi được thông báo; hệ thống phải có review, confirmation, fallback, audit log, monitor và role visibility.
- Production-ready demo cần traceability: issue nào đã đóng, commit nào liên quan, ai phụ trách, lỗi nào đã xử lý và verification nằm ở đâu.
- Monitor dashboard phải phản ánh dữ liệu thật; nếu không có data thì cần empty-state rõ ràng, không được fake metric.
- Fallback đa kênh phải cẩn thận với trạng thái đã attempt để tránh gửi trùng hoặc báo sai kết quả.
- Tài liệu PM quan trọng không kém code khi bàn giao: `WORKLOG.md`, `JOURNAL.md`, PRD và checklist giúp reviewer hiểu hệ thống đã trưởng thành như thế nào.

---

### Nếu làm lại, sẽ làm khác
- Gắn issue number vào commit message/PR title ngay từ đầu để traceability rõ hơn.
- Chuẩn hóa format worklog/journal từ Sprint 1 để tránh phải chỉnh lại cuối dự án.
- Tách production-readiness checklist riêng từ sớm: security, observability, fallback, auth, data quality, tests và docs.
- Thiết kế monitor event schema sớm hơn để tránh phải format lại event names và SLA/fallback metric ở cuối.
- Đưa delivery-status model vào thiết kế ban đầu để SMS/email/telegram không bị lệch trạng thái giữa backend và frontend.

---

### Kế hoạch sau khi hoàn thành
- Chuẩn bị demo script theo flow operator thực tế:
  1. Login.
  2. Tạo incident bằng text hoặc voice.
  3. Review draft.
  4. Review translation/risk.
  5. Chọn recipient scope.
  6. Dispatch qua multi-channel.
  7. Theo dõi monitor/dashboard/history.
- Freeze feature scope cho bản nộp cuối, chỉ nhận bug fix critical.
- Chạy final smoke test trước demo.
- Chuẩn bị PR description đúng format:
  - Summary of changes.
  - List of changed files.
- Không commit `.ai-log/*.jsonl`.
- Đảm bảo hooks/logging setup đã sẵn sàng trước khi tạo PR.

---

### Verification
- GitHub issues reviewed: 50 total visible issues.
- Closed issues: 48 / 50.
- Open issues: #84 demo link / coach tracking, #90 guardrails and rate-limit showcase tracker.
- Latest final PR: #115 `Bugs distributor`, merged.
- Latest CI: backend success, frontend success.
- Core workflow: Ready.
- Auth and role visibility: Ready.
- Voice-to-draft: Ready.
- Multi-channel dispatch: Ready.
- Retry/fallback: Ready.
- Monitor dashboard: Ready.
- Recipient admin / CSV quality: Ready.
- Audit log and traceability: Ready.
- PM documentation: Ready.

---

### Final Submission Checklist
- Product narrative is clear: Flare reduces emergency communication delay by giving operators one governed workflow for drafting, reviewing, translating, dispatching and monitoring alerts.
- Technical architecture is clear: Next.js frontend, FastAPI backend, LangGraph agent orchestration, PostgreSQL-ready data layer and multi-channel delivery services.
- Enterprise controls are visible: authentication, role visibility, rate limiting, guardrails, audit logs, monitor dashboard and data-quality checks.
- Reliability story is clear: retry/fallback graph, SMS/email/telegram delivery status, fallback skipping attempted platforms and monitor metrics.
- Operational handoff is clear: `WORKLOG.md` records decisions and ownership, `JOURNAL.md` records weekly implementation journey, `docs/prd.md` records product scope and readiness.
- GitHub evidence is clear: merged PRs, closed issues, final PR #115 merged with backend/frontend CI success.
- Remaining GitHub housekeeping is identified: #84 and #90 are not product blockers, but should be closed or retained intentionally before final grading depending coach workflow.

**PM judgement:** Flare is ready for final submission as a polished production-ready demo. The system is not just a feature demo; it has the governance, reliability, observability and documentation needed for a professional emergency communication product handoff.

---

## 4. Thông tin khác
* **Link code/demo:**  
  https://github.com/a20-ai-thuc-chien/A20-App-111

* **Link deployment (live):**  
  https://emergency.solareclipse.observer/

* **Câu hỏi cho Coach:**  
  Hệ thống đã hoàn thiện ở mức production-ready demo; nhóm xin feedback cuối về cách trình bày business impact, vận hành thực tế và hướng phát triển sau demo.
