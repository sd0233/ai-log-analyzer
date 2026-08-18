# Signal — AI Log Analyser

An AI-assisted log triage and incident management tool built for application
support workflows. Ingests logs from multiple monitoring sources, normalizes
them into one schema, automatically flags known issue patterns, raises
de-duplicated ServiceNow incidents, and remembers how past incidents were
resolved to suggest fixes for future occurrences.

**Live demo:** `<add your deployed URL here once Part 2 is done>`

---

## The problem

Application support engineers deal with logs from multiple monitoring tools
(Splunk, Geneos, New Relic, ...), each in a different format. Spotting a real
issue, checking whether it's already been reported, raising a ticket, and
remembering what fixed it last time — all of that is manual today. Signal
automates the first pass of that workflow.

## What it does

- **Normalizes** logs from Splunk, Geneos, and New Relic into one common schema
- **Auto-detects format** for ad-hoc uploads — paste or upload a log file in
  any of the three known formats, or an unrecognized one, and it's still
  triaged (falls back to a generic classifier)
- **Flags known issue patterns** (SSL errors, DB connection failures, disk
  space, auth failures, and more) with severity, via a deterministic rules
  engine — explainable by design, not a black-box classifier
- **Answers questions in plain English** — "show me critical SSL errors
  today" — via OpenAI function-calling, with a keyword-based fallback so the
  feature works with zero API key configured
- **Raises ServiceNow incidents without duplicates** — checks for an existing
  open incident on the same issue signature before creating a new one
- **Remembers resolutions** — closing an incident builds/updates a
  self-service knowledge base entry, so the next occurrence of the same issue
  (even on a different host) gets a "here's what fixed it last time"
  suggestion, ranked above generic first-response guidance
- **Live dashboard** — polling-based auto-refresh, animated (Framer Motion),
  built with React + Tailwind
- **Lightweight access gate** — single shared password, bearer-token protected API

## Architecture

Log sources (Splunk / Geneos / New Relic / ad-hoc upload)
│
▼
Format detection + normalization ──uses──▶ issue rules (classification)
│
▼
SQLite — log_events, incidents, ignored_issues,
kb_articles, resolutions
│
┌────┴─────────────────┬───────────────────────┐
▼ ▼ ▼
NL query service Incident creation Resolution engine
(OpenAI + fallback) (dedup + ServiceNow) (KB + past-resolution
suggestions)
│ │ │
└──────────────────────┴────────────────────────┘
│
FastAPI REST API
(bearer-token protected)
│
React + Tailwind dashboard
(Framer Motion, live polling)


## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy |
| Database | SQLite |
| Frontend | React, Vite, Tailwind CSS, Framer Motion, Recharts |
| AI | OpenAI (function-calling), with offline keyword fallback |
| Ticketing | ServiceNow REST API (mock mode by default, zero external accounts required) |
| Auth | Bearer-token, shared-password gate |
| Deployment | Docker, Docker Compose, Nginx, AWS EC2, GitHub Actions (CI/CD) |

## Getting started

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- Git

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env             # defaults work with zero external accounts
python3 scripts/generate_sample_logs.py
python3 scripts/ingest_logs.py
python3 -m uvicorn app.main:app --reload --port 8000
```

### Frontend — separate terminal
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, log in with the password from `backend/.env`
(`APP_PASSWORD`, defaults to `changeme`).

### Environment variables (`backend/.env`)

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_PATH` | SQLite file location | `./data/logs.db` |
| `APP_PASSWORD` | Shared login password | `changeme` — change before deploying |
| `OPENAI_API_KEY` | Enables AI-powered NL query; blank = keyword fallback | *(blank)* |
| `OPENAI_MODEL` | Model for NL query | `gpt-4o-mini` |
| `SERVICENOW_MODE` | `mock` (fake incident numbers) or `live` | `mock` |
| `SERVICENOW_INSTANCE_URL` / `_USERNAME` / `_PASSWORD` | Only needed in `live` mode | *(blank)* |
| `CORS_ORIGINS` | Allowed frontend origin(s) | `http://localhost:5173` |

## API documentation

Interactive Swagger docs are auto-generated and available at
`http://localhost:8000/docs` once the backend is running — every endpoint is
testable directly from the browser.

## Project structure
ai-log-analyzer/
├── backend/
│ ├── app/
│ │ ├── routers/ # auth, events, query, incidents, ingest, resolution
│ │ ├── services/ # log_parser, nl_query, servicenow, rca, format_detector
│ │ ├── log_generators/ # synthetic sample data for Splunk/Geneos/New Relic
│ │ ├── models.py # SQLAlchemy tables
│ │ ├── schemas.py # Pydantic request/response contracts
│ │ ├── issue_rules.py # classification rules + resolution guidance
│ │ └── main.py
│ └── scripts/ # sample data generation + ingestion
└── frontend/
└── src/
├── components/ # EventsDashboard, QueryPanel, UploadPanel, IncidentsPanel, ...
└── api/client.js


## Deployment

Containerized (Docker Compose: FastAPI backend + Nginx-served React frontend)
on a single AWS EC2 instance, with GitHub Actions auto-deploying on every
merge to `main`. See [Part 2 setup below] — full steps in this repo's
deployment notes.

## Known limitations (honest, by design)

- Sample data is synthetic — generated to match real Splunk/Geneos/New Relic
  export formats, not pulled from a live monitoring feed
- Single shared password, not per-user accounts/roles — a deliberate
  MVP scope decision, not an oversight
- SQLite, single-tenant — the architecture and scaling path to
  Postgres + multi-tenancy is documented as a roadmap item, not built
- ServiceNow integration runs in mock mode by default (no real account needed)

## Roadmap

- Multi-tenant architecture (org-scoped data, real user accounts + roles)
- Broader ingestion (Prometheus, generic log-shipping agent) beyond the three
  enterprise-tool-specific parsers
- Integration breadth beyond ServiceNow (Jira, PagerDuty, Slack)
- AI-synthesized resolution suggestions (combining multiple past fixes),
  not just retrieval of the most recent one

## Author

**Sahil Dhote**
Application Support Engineer | Transitioning toward Cloud/DevOps
[GitHub](https://github.com/sd0233) · [LinkedIn](https://linkedin.com/in/sahil-dhote)