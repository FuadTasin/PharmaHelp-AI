<div align="center">

# 💊 PharmaHelp

**AI-powered pharmacy business intelligence, inventory analytics, and procurement.**

Predict stockouts, catch expiring stock, flag supplier price hikes, and ask questions of your pharmacy data in plain language.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=nextdotjs&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

[**Live Demo**](https://pharmahelp-frontend.onrender.com) · [**API Docs**](https://pharmahelp-ai.onrender.com/docs)

</div>

---

## Live Demo

| Service | URL |
|---|---|
| 🖥️ Frontend | https://pharmahelp-frontend.onrender.com |
| ⚙️ Backend API (Swagger) | https://pharmahelp-ai.onrender.com/docs |

> **Note:** Both services are hosted on Render's free tier. If the app has been idle, the initial page load and the first login or chat request may take ~50 seconds while the instances wake up.

## Overview

Pharmacies lose money in three quiet ways: running out of fast-moving medicines, letting stock expire on the shelf, and paying more to suppliers without noticing. PharmaHelp watches for all three.

It combines live inventory analytics with an AI copilot that queries your database and internal SOPs, then turns its findings into actionable purchase requests with human approval before anything is ordered.

## Screenshots

| Inventory | AI Copilot |
|---|---|
| ![Inventory](docs/screenshots/inventory.png) | ![AI Copilot](docs/screenshots/chat.png) |

## How It Works

1. **Monitor:** inventory analytics flag low stock, near-expiry batches, and supplier price hikes.
2. **Ask:** staff query the AI copilot in plain language, backed by live data and SOP policies.
3. **Draft:** the copilot or a staff member drafts a restock purchase request.
4. **Approve:** an admin approves or rejects it. Nothing is ordered without human sign-off.

## Key Features

| Module | Route | What it does |
|---|---|---|
| **Inventory** | `/inventory` | Tracks medicine batches, 30-day sales velocity (`usl_30d`), days-to-stockout alerts, near-expiry warnings, and supplier cost hikes (`cuc_bdt` vs. `puc_bdt`). |
| **Procurement** | `/procurement` | Create restock requests manually or via AI draft, with an Admin **Approve / Reject** workflow. |
| **AI Copilot** | `/chat` | Natural-language assistant backed by live database tools and `pgvector` retrieval over pharmacy SOP policies. Admins can ingest new policy documents directly from the UI. |
| **Access Control** | `/login` | JWT authentication with `admin` and `staff` roles. |
| **MCP Server** | — | Exposes pharmacy tools, resources, and prompts to any MCP-compatible client via FastMCP. |

## Architecture

```mermaid
flowchart LR
    UI[Next.js Frontend] -->|REST + JWT| API[FastAPI Backend]
    API --> DB[(PostgreSQL 17 + pgvector)]
    API --> TEI[HF TEI Embeddings]
    API <-->|tool calls| LLM[LLM Provider]
    TEI --> DB

    MCPClient[External MCP Client] <-->|stdio / MCP| MCP[FastMCP Server]
    MCP --> DB
```

> The MCP server is a standalone entrypoint for external MCP clients (for example, desktop AI assistants). The web app's copilot runs through the FastAPI backend and does not use the stdio server.

## Tech Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python 3.12, FastAPI, SQLAlchemy (async), Alembic, Pydantic v2, FastMCP |
| **Database** | PostgreSQL 17 with `pgvector` |
| **Embeddings** | Hugging Face Text Embeddings Inference (`unsloth/embeddinggemma-300m`) |
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS, Lucide Icons, React Markdown |
| **Infrastructure** | Docker Compose, Render |

## Quick Start

### Prerequisites

- Docker and Docker Compose
- An API key for your LLM provider

### 1. Configure the environment

Create a `.env` file in the repository root:

```env
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=pharmahelp
SECRET_KEY=<generate with: openssl rand -hex 32>
LLM_API_KEY=<your-llm-api-key>
CORS_ORIGINS=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:7002
```

### 2. Start the stack

```bash
docker compose up --build
```

### 3. Run migrations and seed sample data

In a new terminal:

```bash
docker compose exec pharmahelp-api alembic upgrade head
docker compose exec pharmahelp-api python scripts/seed_users.py
docker compose exec pharmahelp-api python scripts/seed_batches.py
docker compose exec pharmahelp-api python scripts/seed_procurement.py
docker compose exec pharmahelp-api python scripts/ingest_knowledge.py
```

### 4. Open the app locally

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API docs (Swagger) | http://localhost:7002/docs |

## MCP Server

PharmaHelp exposes live pharmacy data through the Model Context Protocol (`Backend/app/mcp/server.py`).

**Tools**

| Tool | Purpose |
|---|---|
| `predict_stockouts` | Forecast which medicines will run out based on 30-day sales velocity |
| `get_expiry_and_slow_movers` | Surface near-expiry batches and slow-moving stock with capital at risk |
| `detect_supplier_price_hikes` | Compare current vs. previous unit cost per supplier |
| `create_purchase_request` | Draft a restock request for admin review |
| `search_policies` | Semantic search over SOP documents via `pgvector` |

**Also included:** batch resources and risk-briefing prompts.

Verify the MCP server locally:

```bash
cd Backend
uv run python scripts/mcp_check.py
```

Or launch the stdio entrypoint for an MCP client:

```bash
cd Backend
uv run python -m app.mcp.stdio
```

## Roles & Permissions

| Capability | Staff | Admin |
|---|:---:|:---:|
| View inventory and alerts | ✅ | ✅ |
| Use AI copilot | ✅ | ✅ |
| Create purchase requests | ✅ | ✅ |
| Approve / reject requests | ❌ | ✅ |
| Ingest policy documents | ❌ | ✅ |

> Accounts are pre-provisioned. See [Limitations](#limitations).

## Limitations

> **Testing build:** This project is configured for evaluation and testing purposes.

- **No user registration.** New accounts cannot be created through the app. Sign-in is limited to the pre-seeded `admin` and `staff` accounts.
- **Shared demo data.** The live demo uses sample data and may be reset at any time. Don't enter real or sensitive information.

### Test Accounts

| Role | Email | Password |
|---|---|---|
| **Admin** | `admin@pharmastock.ai` | `AdminPassword123!` |
| **Staff** | `staff@pharmastock.ai` | `StaffPassword123!` |

> These are demo-only credentials for sample data. Never reuse them on a real deployment.

## Project Structure

```text
PharmaHelp/
├── Backend/               # FastAPI app, FastMCP server, Alembic migrations, seed scripts
├── Frontend/              # Next.js 15 application (Inventory, Procurement, AI Copilot)
├── docs/screenshots/      # README images
├── docker-compose.yaml    # Local multi-container stack (API, Frontend, Postgres + pgvector)
└── README.md
```

## Roadmap

- [ ] Automated reorder suggestions on a schedule
- [ ] Supplier comparison and lead-time tracking
- [ ] Email / WhatsApp alerts for critical stockouts
- [ ] Audit log for procurement approvals

## Contributing

Contributions are welcome. Please open an issue to discuss major changes, then submit a pull request.

---

<div align="center">

Built by **Md. Fuad Hasan Tasin**

</div>