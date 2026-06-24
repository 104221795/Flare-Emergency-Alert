# Flare — AI-Powered Emergency Communication System for Schools

An AI-driven system that helps school administrators generate, translate, and deliver emergency messages across multiple channels in under 2 minutes.

---

## Table of Contents

- [0. Deliverables](#0-deliverables)
- [1. Overview](#1-overview)
- [2. Core Idea](#2-core-idea)
- [3. Key Features](#3-key-features)
- [4. System Architecture](#4-system-architecture)
- [5. Product Usage Guide](#5-product-usage-guide)
- [6. Tech Stack](#6-tech-stack)
- [7. Project Structure](#7-project-structure)
- [8. Local Setup Instructions](#8-local-setup-instructions)
- [9. Testing](#9-testing-required-before-deployment)
- [10. Deployment](#10-deployment-railway)

---

## 0. Deliverables

- **Live URL:** https://a20-app-111.solareclipse.observer
- **Demo Video:** https://youtu.be/dN2FVreuodE
- **Pitch Deck:** https://canva.link/9opcfxfpga8pi1v
- **Weekly Journal:** [JOURNAL.md](./JOURNAL.md)
- **Worklog:** [WORKLOG.md](./WORKLOG.md)
- **Evaluation Evidence:** [evaluation-report.md](/docs/evaluation-report.md)
- **Architecture Diagram:** [architecture-diagram.svg](/docs/architecture-diagram.svg)

---

## 1. Overview

This project is a **multi-agent system** designed to automate emergency communication in schools. Instead of manually drafting and sending messages across platforms, the system:

- Generates structured emergency messages based on incident details
- Translates them into multiple languages
- Distributes them across channels (Email, SMS, Telegram)
- Monitors delivery and system health

=> Goal: Reduce communication time from **30–45 minutes → under 2 minutes**

---

## 2. Core Idea

Flare is an **AI Decision + Communication System** designed for high-stakes emergency scenarios where response time and accuracy are mission-critical. Unlike traditional notification tools, Flare automates the intelligence behind the message, not just the delivery.

### The Problem

Traditional emergency workflows are often fragmented across tools, dependent on slow manual coordination, and prone to human error. This leads to inconsistent messaging and a lack of auditability during a crisis.

### The Solution

Flare combines AI drafting, translation, review, and delivery into one controlled pipeline:

- **AI-Driven Drafting:** Rapid incident-to-alert creation with risk-aware validation.

- **Multi-Channel Dispatch:** Secure, consistent messaging across email, SMS, and messaging apps.

- **Localization:** Built-in translation support for diverse communities.

- **Auditability:** Full workflow traceability and logging for post-incident review.

### Target Users

- School IT Administrators
- School Leadership
- School Administrative Staff
- Teachers

---

## 3. Key Features

### Drafter agent

- Converts raw incident input into structured emergency messages
- Maintain tone: clear, calm, authoritative
- Applies severity-based formatting (Low → Critical)

### Translator agent

- Translates messages into multiple languages
- Performs consistency checks and confidence scoring
- Flagging for inconsistencies

Supports:

- Vietnamese (VI)
- Chinese (ZH/CN)
- Korean (KO)

### Human-in-the-loop Review

- Editable draft and translation workspace
- Final **read-only preview before sending**

### Distributor agent (Multi-Channel Distribution)

- Email (SendGrid)
- SMS (MacroDroid via webhook)
- Telegram

### Monitoring System

- Tracks delivery status (success / failure / partial)
- Logs all events for audit and debugging
- Provides system-level metrics

---

## 4. System Architecture

![Architecture Diagram](/docs/architecture-diagram.svg)

---

## 5. Product Usage Guide

1. **Login / Signup**
   - Create an admin account or log in with an existing admin account.
   - Admins and operators can create alerts, manage recipients, and monitor delivery.
   - Viewers can only view sent message history.

2. **Manage Recipients**
   - Open the Admin dashboard.
   - Add recipients manually or import recipients with CSV.
   - Confirm each recipient has the correct email, phone number, department, and active status.

3. **Create an Emergency Alert**
   - Open the main dashboard.
   - Select or enter the incident type.
   - Enter the incident details.
   - Use voice input if needed.
   - Generate the draft.

4. **Review the Draft**
   - Check the generated subject, body, severity, and recommended wording.
   - Edit the message if needed before dispatch.

5. **Translate the Message**
   - Select target languages such as Vietnamese, Chinese, or Korean.
   - Review translated messages before sending.

6. **Select Dispatch Channels**
   - Choose available channels: Email, SMS, and/or Telegram.
   - Review the final dispatch preview.
   - For high-severity alerts, complete the confirmation modal before sending.

7. **Send and Track Delivery**
   - Send the alert.
   - Review Delivery Results for each channel.
   - If a channel fails, the system can retry or fall back to the next available channel.

8. **Monitor System Health**
   - Open the Monitor dashboard.
   - Review SLA rate, delivery coverage, channel reliability, workflow performance, platform health, and recent system events.

9. **View History**
   - Open the History page or sidebar.
   - Resume draft workflows if needed.
   - View sent alerts and delivery records.

---

## 6. Tech Stack

| Layer             | Technology                                                       |
| :---------------- | :--------------------------------------------------------------- |
| **Frontend**      | Next.js (App Router), React, Tailwind CSS                        |
| **Backend**       | FastAPI (Asynchronous Python), SQLAlchemy ORM                    |
| **Database**      | PostgreSQL                                                       |
| **AI / LLMs**     | Google Gemini (Production), OpenAI (Production), Ollama (Local)  |
| **Orchestration** | LangGraph (Multi-agent workflows)                                |
| **Observability** | LangSmith tracing, internal audit logs, monitor dashboard        |
| **Messaging**     | SendGrid API (Email), Telegram Bot API, MacroDroid (SMS Gateway) |
| **Deployment**    | Railway (PaaS), Uvicorn                                          |

---

## 7. Project Structure

```bash
├── frontend/
│   ├── e2e/                          # Playwright end-to-end tests
│   │   └── main-workflow.spec.js
│   ├── src/
│   │   ├── app/                      # Next.js App Router pages
│   │   │   ├── about/                # About / landing information page
│   │   │   ├── admin/                # Admin dashboard route
│   │   │   ├── dashboard/            # Main alert creation and dispatch route
│   │   │   ├── history/              # Sent message history route
│   │   │   ├── login/                # Login route
│   │   │   ├── monitor/              # Monitor dashboard route
│   │   │   ├── signup/               # Signup route
│   │   │   ├── globals.css           # Global styles
│   │   │   ├── layout.jsx            # Root layout
│   │   │   └── page.jsx              # Public landing page
│   │   ├── components/
│   │   │   ├── admin/                # Admin tabs, recipient table, audit table, import/export UI
│   │   │   ├── auth/                 # Authentication providers/components
│   │   │   ├── dashboard/            # Alert creation, draft review, translation, voice input
│   │   │   │   ├── dispatch/         # Dispatch preview, channel selection, delivery results
│   │   │   │   └── sidebar/          # History, drafts, deleted workflows sidebar
│   │   │   ├── layout/               # Shared app shell, header, footer, public header, guide modal
│   │   │   ├── monitor/              # Monitor dashboard cards, charts, tables, recent events
│   │   │   ├── ui/                   # Shared UI/loading skeleton components
│   │   │   └── Navigation.jsx        # Shared navigation component
│   │   ├── hooks/                    # React hooks for admin and dashboard state/actions
│   │   └── lib/                      # API client, auth/session helpers, workflow utilities
│   ├── tests/                        # Vitest unit, hook, page, and component tests
│   ├── .env.local.example            # Example frontend environment variables
│   ├── package.json                  # Frontend scripts and dependencies
│   ├── playwright.config.js
│   └── vitest.config.mjs
│
├── backend/
│   ├── agents/                       # AI agent logic: drafter, translator, distributor, monitor
│   ├── api/                          # FastAPI routers/endpoints
│   ├── graphs/                       # LangGraph workflow definitions
│   ├── infrastructure/               # Cross-cutting infrastructure
│   ├── models/                       # SQLAlchemy ORM models
│   ├── prompts/                      # LLM prompt files and emergency templates
│   │   └── templates/                # Template files by incident category
│   ├── services/                     # Business/domain services
│   ├── tests/                        # Pytest suite for APIs, services, agents, graphs, rate limiting
│   ├── workflows/                    # Workflow execution helpers
│   │   └── graph_runner.py           # Central LangGraph/LangSmith run wrapper
│   ├── agent.py                      # Public backend workflow/agent entry point
│   ├── config.py                     # Environment/config settings
│   ├── database.py                   # Database engine/session/table initialization
│   └── logger.py                     # Logging configuration
│
├── README.md
├── WORKLOG.md                        # Technical decisions and implementation notes
├── JOURNAL.md                        # Weekly learning/product journal
├── AGENTS.md                         # AI tooling/logging instructions, if present
├── requirements.txt                  # Backend Python dependencies
├── package.json                      # Root scripts, including combined test command
└── Procfile                          # Railway backend process command
```

---

## 8. Local Setup Instructions

### Prerequisites

- Python 3.11+ (recommended)
- Node.js 18+ / npm 10+
- PostgreSQL (for production-like local development)
- Git

### 1. Clone the repository

```bash
git clone <repo-url>
cd <repo-root>
```

---

### 2. Backend setup

```bash
cd backend

# Create a virtual environment
python -m venv venv

# Activate
source venv/bin/activate       # Linux/Mac
# or:
venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
```

```bash
# Run this to get the IPv4 Address
ipconfig
# Paste the IPv4 Address into PUBLIC_BACKEND_URL in `.env`
```

### 3. External services

**PostgreSQL (Database)**

1.  Download: https://www.postgresql.org/download

2.  During installation: **Remember your password**

3.  Create a database (example: `a20_db`)

4.  Fill in `.env`:

```env
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/<database_name>
```

---

**SendGrid (Email Delivery)**

1.  Register account: https://sendgrid.com/

2.  Verify sender authentication:
    https://app.sendgrid.com/settings/sender_auth\
    → This will be your `FROM_EMAIL` in `.env`

3.  Create API key: https://app.sendgrid.com/settings/api_keys

4.  Fill in `.env`:

```env
SENDGRID_API_KEY=your_key_here
FROM_EMAIL=your_verified_email
```

---

**Telegram**

1. Find BotFather in Telegram app -> type command:

```
/start
/newbot
```

2. Name your bot and you will receive the bot token:

```
TELEGRAM_BOT_TOKEN = "123456:ABC-xyz..."
```

3. Getting chat_id:

- Make sure you send a random message to the bot first.
- Remmeber to place your bot token in the url before running on browser:

```
https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
```

- The result after running the url on browser:

```
"chat": {
    "id": 123456789,  -> your chat_id
    "first_name": "...",
}
```

---

**MacroDroid SMS Gateway Setup**

1. Install MacroDroid

Install app: `MacroDroid on Google Play`

_Notes: After installing, make sure you enable SMS permission for MacroDroid in your Android device settings._

2. Create SMS Macro

Open: `MacroDroid → Add Macro`

3. Configure Trigger

Choose: `Triggers → Webhook (URL)`

Webhook Identifier: `sms`

4. Webhook URL

MacroDroid generates a URL like:

`https://trigger.macrodroid.com/<device-id>/sms`

Save this URL in the backend `.env`.

5. Create Variables

Open: `MacroDroid → Macros (select your created Macro) -> Variables`

Create Global String variables:

```
| Variable Name    | Type   | Value            |
| ---------------- | ------ | ---------------- |
| phone_number     | String | {v=phone_number} |
| sms_message      | String | {v=sms_message}  |
| message_id       | String | {v=message_id}   |
| BASE_URL         | String | {v=BASE_URL}     |
```

6. Add Action → Send SMS

Choose: `Actions → Messaging → Send SMS`

Phone Number: `{v=phone_number}`

Message text: `{v=sms_message}`

Important:

- Android phone MUST contain a SIM card.
- SIM must have SMS balance.
- SIM must be able to send SMS manually.

7. Add Success Callback Action

After "Send SMS", add: `Actions → Web Interactions → HTTP Request`

HTTP Request Settings:

- Request method: `POST`
- URL: `(your callback endpoint) ({v=BASE_URL}/api/sms-callback)`
- Timeout (s): 10

In the Content Body tab:

- Content Type: `application/json`
- Content Body: select `Text`

```json
{
  "message_id": "[v=message_id]",
  "phone_number": "[v=phone_number]",
  "status": "delivered"
}
```

8. Test Webhook

Python example:

```python
import requests

url = "https://trigger.macrodroid.com/DEVICE_ID/sms"

params = {
      "phone_number": "<your_test_phone_number>",
      "sms_message": "Hello!",
      "message_id": "test-123"
}

response = requests.get(url, params=params)

print(response.status_code)
print(response.text)
```

9. Verify MacroDroid Logs

Open:

MacroDroid → System Log

Expected:

- Webhook Triggered
- Sending SMS
- HTTP Request Success

---

**Redis (Local Rate Limiting)**

Redis is optional for local development, but recommended when testing production-like rate limiting. By default, the app can use in-memory rate limiting. To test Redis-backed rate limiting locally, run Redis and set `RATE_LIMIT_BACKEND=redis` in the backend `.env` file.

1. Start Redis locally with Docker:

```bash
docker run --name flare-redis -p 6379:6379 -d redis:7-alpine
```

2. Confirm Redis is running:

```bash
docker ps
```

3. Test the Redis connection:

```bash
docker exec -it flare-redis redis-cli ping
```

Expected output:

```text
PONG
```

4. Configure Redis in the backend `.env` file:

```env
RATE_LIMIT_ENABLED=true
RATE_LIMIT_BACKEND=redis
REDIS_URL=redis://localhost:6379/0
```

5. Optional: verify rate-limit keys are being written to Redis:

```bash
docker exec -it flare-redis redis-cli keys "rate_limit:*"
```

Useful local Redis commands:

```bash
# Stop Redis
docker stop flare-redis

# Start Redis again
docker start flare-redis

# Remove the Redis container completely
docker rm -f flare-redis

# Clear local Redis data
docker exec -it flare-redis redis-cli flushdb
```

---

**Google OAuth Setup**

1.  Create Project: Go to the [Google Cloud Console](https://console.cloud.google.com), create a new project (or select an existing one).
2.  Configure Consent Screen (Required First):
    - Navigate `to APIs & Services` > `OAuth consent screen`.
    - Choose `User Type` (usually `External` for public apps).
    - Fill in the mandatory app information (App name, support email, developer contact info).
3.  Create Credentials:
    - Go to the `Credentials` tab in the left sidebar.
    - Click `+ Create Credentials` at the top and select `OAuth client ID`.
    - `Authorized JavaScript origins`: Add your frontend URL (e.g., `http://localhost:3000` or `https://your-app.railway.app`).
    - Copy the `Client ID` and add it to your `.env` and `.env.local` files:
      ```env
      GOOGLE_CLIENT_ID=your_id_here                 # .env
      NEXT_PUBLIC_GOOGLE_CLIENT_ID=your_id_here     # .env.local
      ```

---

**LangSmith (Evaluation Evidence)**

LangSmith is optional for running the app, but recommended for evaluation and debugging because it records LangGraph workflow traces for drafting, translation, dispatch, fallback, and monitoring.

1. Create a LangSmith account:

```text
https://smith.langchain.com
```

2. Create an API key in LangSmith:

- Go to **Settings** → **API Keys**
- Create a new key
- Copy the key immediately

3. Add these variables to the backend `.env` file:

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=flare
```

4. Open LangSmith and check the project named `flare` after running the workflow

---

### 4. Frontend setup

```bash
# Install dependencies
cd frontend
npm install

# Configure environment variables
cp .env.local.example .env.local
```

---

### 5. Running the System

**Start backend**

```bash
# In the project root directory
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend

**Start frontend**

```bash
cd frontend
npm run dev
```

---

**Run Ollama (Optional)**

```bash
ollama run <model_name>
```

---

### Access

Frontend: http://localhost:3000  
Backend API: http://localhost:8000

---

## 9. Testing (Required before deployment)

### Running Backend Unit Tests

```bash
cd backend
pytest
```

You should see:

- All tests passing (✔)
- Coverage across API, workflows, agents, and services

---

### Running Specific Backend Tests

```bash
# Run a specific test file
pytest backend/tests/test_orchestration.py

# Run a specific test function
pytest backend/tests/test_orchestration.py::test_orchestrate_send
```

---

### Running Frontend Tests

```bash
cd frontend
npm run test
```

> Important: Make sure all tests pass before deploying.

---

## 10. Deployment (Railway)

### 1. Create a Railway Project

1. Go to: https://railway.app
2. Create a new project
3. Select **Deploy from GitHub Repo**
4. Choose your repository

---

### 2. Add PostgreSQL

1. In Railway dashboard → **Add New Service**
2. Choose **Database** and select **PostgreSQL**
3. Wait for the service to be online and Railway will automatically generate a `DATABASE_URL`

---

### 3. Add Redis

1. In Railway dashboard → **Add New Service**
2. Choose **Database** and select **Redis**
3. Wait for the service to be online and Railway will automatically generate a `REDIS_URL`

---

### 4. Configure backend service

1. Go to your backend service → **Variables** tab and configure `.env` variables

- Make sure:
  - `DATABASE_URL` comes from Railway PostgreSQL and `REDIS_URL` comes from Railway Redis
  - Set `PUBLIC_BACKEND_URL` to your backend URL (e.g., `https://your-backend.up.railway.app`)
  - Set `CORS_ALLOWED_ORIGINS` to your frontend URL (e.g., `https://your-frontend.up.railway.app`)
  - All external services are properly configured

2. Go to **Settings** tab
3. Turn on `Wait for CI`
4. Set **Custom Build Command** to:

```bash
pip install -r requirements.txt
```

- Railway will automatically:
  - Install dependencies `requirements.txt`
  - Start the server using [`Procfile`](./Procfile)
  - Create tables in the database

---

### 4. Deploy Frontend

1. Add new service → Deploy from GitHub Repo
2. Set root directory to `frontend/`
3. Turn on `Wait for CI`
4. Under **Public Networking**, select `Generate Domain` and add the resulting URL to the `CORS_ALLOWED_ORIGINS` field in the backend environment variables.
5. Add environment variables if needed
6. Set **Custom Build Command** to:

```bash
npm install && npm run build
```

5. Set **Custom Start Command** to:

```bash
npm run start
```

---

### 5. Verify Deployment

- Access your frontend URL and test full flow: add recipient → create alert → translate → send → monitor
