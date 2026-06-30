# 🚨 War Room Crisis Manager

> **An autonomous crisis response agent that detects outages, churn risk, and PR incidents from logs, NPS scores, and emails — then auto-creates a Slack war room, assigns the right people, and generates role-specific playbook actions with deadlines, in seconds.**

---

## 📸 Overview

When a crisis hits — a critical outage, a furious churn-risk email from your biggest client, a brutal NPS score — every minute of confusion costs trust. War Room Crisis Manager detects the trigger, assesses severity and root cause, spins up a dedicated Slack channel, pulls in the right people, and hands each person a specific action with a deadline. No scrambling. No "who's on this?"

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│   Trigger Sources: Log Webhook · NPS/CSAT Webhook · Email   │
│   POST /events/log · /events/nps · /events/email            │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  CrisisOrchestrator                         │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  1. CrisisDetector                                    │   │
│  │  from_log_event()   → OUTAGE, severity CRITICAL       │   │
│  │  from_nps_event()   → CHURN_RISK, severity by score   │   │
│  │  from_email_event() → keyword-matched severity        │   │
│  │  assess() → CrisisAssessment: type, confidence,       │   │
│  │  root_cause, urgency_reason, recommended_actions      │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  2. PlaybookEngine                                    │   │
│  │  Generates 3 role-specific ActionAssignments:         │   │
│  │  • Account Manager — retention response (10 min)      │   │
│  │  • Lead Engineer — technical containment (15 min)     │   │
│  │  • CEO — executive reassurance (20 min)               │   │
│  │  Action body is crisis-type-specific (outage vs       │   │
│  │  churn_risk vs PR get different scripts)              │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  3. SlackWarRoomService                               │   │
│  │  Creates dedicated #warroom-{client}-{date} channel   │   │
│  │  Invites: Account Manager, Lead Engineer, CEO         │   │
│  │  Pins a summary message with full assessment +        │   │
│  │  assignments + deadlines                              │   │
│  └──────────────────────────────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  4. WarRoomRepository — persists full crisis record   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 3 Trigger Sources

| Source | Detects | Default Severity |
|--------|---------|------------------|
| **Log Event** | Production outages, service degradation | CRITICAL |
| **NPS/CSAT Event** | Severe customer dissatisfaction | HIGH if score > 2, else CRITICAL |
| **Email Event** | Churn signals via keyword matching (cancel, terminate, switch, refund) | CRITICAL if matched, else HIGH |

---

## 💬 Sample War Room Output

```
🚨 #warroom-acmecorp-20260625 created

Crisis Type: CHURN_RISK | Severity: CRITICAL | Confidence: 88%

Root Cause: Severe dissatisfaction likely tied to unresolved 
product, service, or trust breakdown.

Urgency: High ACV account signaled churn risk and requires 
immediate executive attention.

📋 Action Assignments:

👤 Sarah Chen (Account Manager) — Due in 10 min
   Send high-empathy retention response
   "Acknowledge the specific failure. Do not over-explain..."

👤 Raj Patel (Lead Engineer) — Due in 15 min
   Review last 30 days of support tickets and delivery misses
   "1) Pull ticket history. 2) Identify pattern..."

👤 CEO — Due in 20 min
   Deliver executive reassurance and unblock escalation
   "Personal call to the champion. Offer concrete remediation..."

Participants added: @sarah.am @raj.engineer @ceo
```

---

## 📁 Folder Structure

```
war-room-crisis-manager/
├── app/
│   ├── orchestrator.py         # CrisisOrchestrator — main coordination
│   ├── services/
│   │   ├── detector.py         # CrisisDetector — trigger classification + assessment
│   │   ├── playbooks.py        # PlaybookEngine — role-specific action generation
│   │   └── slack_service.py    # SlackWarRoomService — channel creation + invites
│   ├── repositories.py         # Client + WarRoom persistence
│   ├── models.py                # Pydantic models (TriggerEvent, CrisisAssessment, etc.)
│   ├── api.py                   # FastAPI routes
│   ├── config.py                # Settings
│   ├── logging.py               # structlog setup
│   └── main.py                  # FastAPI app
├── data/
│   └── clients.json             # Client roster (account manager, engineer, Slack IDs)
├── tests/
│   ├── test_detector.py
│   └── test_orchestrator.py
├── .env.example
├── docker-compose.yml
└── Dockerfile
```

---

## ⚡ Quick Start

### 1. Clone & Configure
```bash
git clone <repo-url>
cd war-room-crisis-manager
cp .env.example .env
# Add SLACK_BOT_TOKEN, SLACK_CEO_USER_ID, etc.
```

### 2. Configure Clients
Edit `data/clients.json` with your client roster — account manager, lead engineer, Slack user IDs.

### 3. Run with Docker
```bash
docker-compose up --build
```

### 4. Trigger a Crisis Manually
```bash
curl -X POST http://localhost:8000/events/nps \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "acme-corp",
    "score": 1,
    "comment": "This is unacceptable, we are evaluating alternatives."
  }'
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/events/log` | Trigger from production log/monitoring webhook |
| `POST` | `/events/nps` | Trigger from NPS/CSAT score drop |
| `POST` | `/events/email` | Trigger from inbound email keyword match |
| `GET` | `/war-rooms` | List all active/past war rooms |
| `GET` | `/war-rooms/{id}` | Get specific crisis record |
| `GET` | `/health` | Health check |

---

## ⚙️ Configuration

| Variable | Description |
|----------|-------------|
| `SLACK_BOT_TOKEN` | Slack bot with channel creation permission |
| `SLACK_CEO_USER_ID` | Default CEO Slack user ID |
| `SLACK_ACCOUNT_MANAGER_USER_ID` | Default AM fallback |
| `SLACK_LEAD_ENGINEER_USER_ID` | Default engineer fallback |
| `CHURN_KEYWORD_LIST` | Comma-separated churn-risk keywords for email scanning |

---

## 🚀 Scaling Path

| Stage | Upgrade |
|-------|---------|
| **Now** | JSON client roster + manual trigger |
| **Agency** | PostgreSQL client DB, PagerDuty/Opsgenie integration |
| **SaaS** | Multi-tenant per-client war room templates, post-mortem auto-generation |
| **Enterprise** | Status page auto-update, customer comms automation, SLA breach tracking |

---

## 📦 Built With

- **FastAPI** — REST API + webhook triggers
- **Deterministic Crisis Detector** — Type + severity classification (no LLM latency)
- **Playbook Engine** — Crisis-type-specific role assignments
- **Slack API** — Automated war room channel creation
- **Pydantic v2** — Strictly typed models
- **structlog** — Structured logging
- **pytest** — Detector + orchestrator test coverage
- **Docker** — Reproducible deployment

---

*Day 26/27 — Built by Pranav | IIT Kharagpur · AI Automation Agency*