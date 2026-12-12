<div align="center">

# 💊 PharmaHelp

**AI-powered pharmacy business intelligence, inventory analytics, and procurement.**

Predict stockouts, catch expiring stock, flag supplier price hikes, and ask questions of your pharmacy data in plain language.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=nextdotjs&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

</div>

---

## Overview

Pharmacies lose money in three quiet ways: running out of fast-moving medicines, letting stock expire on the shelf, and paying more to suppliers without noticing. PharmaHelp watches for all three.

It combines live inventory analytics with an AI copilot that can query your database and your internal SOPs, then turns its findings into actionable purchase requests, with human approval before anything is ordered.

## Key Features

| Module | Route | What it does |
|---|---|---|
| **Inventory** | `/inventory` | Tracks medicine batches, 30-day sales velocity (`usl_30d`), days-to-stockout alerts, near-expiry warnings, and supplier cost hikes (`cuc_bdt` vs. `puc_bdt`). |
| **Procurement** | `/procurement` | Create restock requests manually or via AI draft, with an Admin **Approve / Reject** workflow. |
| **AI Copilot** | `/chat` | Natural-language assistant backed by live database tools and `pgvector` retrieval over your SOP policies. Admins can ingest new policy documents. |
| **Access Control** | — | JWT authentication with `admin` and `staff` roles. |
| **MCP Server** | — | Exposes pharmacy tools, resources, and prompts to any MCP-compatible client. |

## Architecture

```mermaid
flowchart LR
    UI[Next.js Frontend] -->|REST + JWT| API[FastAPI Backend]
    API --> DB[(PostgreSQL 17 + pgvector)]
    API --> TEI[HF TEI Embeddings]
    API --> LLM[LLM Provider]
    LLM <-->|tool calls| MCP[FastMCP Server]
    MCP --> DB
    TEI --> DB
```

## Tech Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python 3.12, FastAPI, SQLAlchemy (async), Alembic, Pydantic v2, FastMCP |
| **Database** | PostgreSQL 17 with `pgvector` |
| **Embeddings** | Hugging Face Text Embeddings Inference (`unsloth/embeddinggemma-300m`) |
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS, Lucide Icons |
| **Infrastructure** | Docker Compose |

## Quick Start

### Prerequisites

- Docker and Docker Compose
- An API key for your LLM provider

### 1. Configure the environment

```bash
cp .env.example .env
```

Then edit `.env`:

| Variable | Description |
|---|---|
| `LLM_API_KEY` | API key for the LLM provider used by the copilot |
| `SECRET_KEY` | Secret used to sign JWTs. Generate one with `openssl rand -hex 32` |

### 2. Start the stack

```bash
docker compose up --build
```

### 3. Open the app

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API docs (Swagger) | http://localhost:8000/docs |

> **Note:** Ports above are defaults. Adjust them to match your `docker-compose.yml`.

## MCP Server

PharmaHelp exposes live pharmacy data through the Model Context Protocol.

**Tools**

| Tool | Purpose |
|---|---|
| `predict_stockouts` | Forecast which medicines will run out, based on sales velocity |
| `get_expiry_and_slow_movers` | Surface near-expiry batches and slow-moving stock |
| `detect_supplier_price_hikes` | Compare current vs. previous unit cost per supplier |
| `create_purchase_request` | Draft a restock request for admin review |
| `search_policies` | Semantic search over SOP documents via `pgvector` |

**Also included:** batch resources and risk-briefing prompts.

## Roles & Permissions

| Capability | Staff | Admin |
|---|:---:|:---:|
| View inventory and alerts | ✅ | ✅ |
| Use AI copilot | ✅ | ✅ |
| Create purchase requests | ✅ | ✅ |
| Approve / reject requests | ❌ | ✅ |
| Ingest policy documents | ❌ | ✅ |

> Adjust this table to match your actual permissions.

## Project Structure

```text
pharmahelp/
├── backend/      # FastAPI app, MCP server, Alembic migrations
├── frontend/     # Next.js application
├── docker-compose.yml
└── .env.example
```

> Update to reflect your real layout.

## Roadmap

- [ ] Automated reorder suggestions on a schedule
- [ ] Supplier comparison and lead-time tracking
- [ ] Email / WhatsApp alerts for critical stockouts
- [ ] Audit log for approvals

## Contributing

Contributions are welcome. Please open an issue to discuss major changes, then submit a pull request.

## License

Distributed under the **[Md. Fuad Hasan Tasin]** license. See `LICENSE` for details.