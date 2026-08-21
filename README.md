# 🇮🇳 India Economic Survey Intelligence Platform

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3+-61DAFB.svg?style=flat-square&logo=react&logoColor=black)](https://react.dev)
[![Supabase](https://img.shields.io/badge/Supabase-pgvector%20%2B%20Auth-3ECF8E.svg?style=flat-square&logo=supabase&logoColor=white)](https://supabase.com)
[![Embeddings](https://img.shields.io/badge/Embeddings-BAAI%2Fbge--m3%20(1024--dim)-FF6F00.svg?style=flat-square&logo=huggingface&logoColor=white)](https://huggingface.co/BAAI/bge-m3)
[![LLM Agent](https://img.shields.io/badge/Agent-Claude%20Tool--Calling-D97706.svg?style=flat-square&logo=anthropic&logoColor=white)](https://anthropic.com)
[![Docker](https://img.shields.io/badge/Docker-Compose%20Ready-2496ED.svg?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com)

An enterprise-grade, full-stack **Retrieval-Augmented Generation (RAG)** and **Autonomous Agent Platform** designed for deep economic policy research on official **Indian Economic Surveys**. 

The platform combines **local dense vector embeddings (BAAI/bge-m3)**, **Supabase pgvector with HNSW indexing**, an autonomous **Claude Tool-Calling Agent Loop**, and an interactive **Financial Observatory UI** built in React.

---

## 🏛️ System Architecture

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│                           ADMIN INGESTION PIPELINE                             │
└────────────────────────────────────────────────────────────────────────────────┘
  Official Survey PDF (e.g. 2024-25 Vol 1)
                    │
                    ▼
     [ PyPDF / PDFPlumber Extraction ] ──► Extracts Text, Tables, Chapters & Pages
                    │
                    ▼
     [ Page-Aware Structure Chunking ] ──► Preserves Metadata (Year, Chapter, Page)
                    │
                    ▼
     [ BAAI/bge-m3 Local Embeddings ]  ──► 1024-dim Dense Vector (100% Free / Local)
                    │
                    ▼
  [ Supabase PostgreSQL + pgvector ]   ──► Stored with HNSW Fast Similarity Index

──────────────────────────────────────────────────────────────────────────────────

┌────────────────────────────────────────────────────────────────────────────────┐
│                        AGENTIC RESEARCH QUERY WORKFLOW                         │
└────────────────────────────────────────────────────────────────────────────────┘
  User Research Query (Chat / Research Studio)
                    │
                    ▼
     [ Claude Tool-Calling Agent Loop ]
          │  (Iterative Reasoning & Tool Execution)
          ├──► search_surveys     ──► Top-K Hybrid/Vector Search in Supabase pgvector
          ├──► compare_years      ──► Multi-year time-series alignment
          ├──► get_indicator      ──► Direct lookup for GDP, CPI, Capex, Deficit
          ├──► calculate          ──► Deterministic Math Engine (CAGR, Deltas, %)
          └──► verify_sources     ──► Source grounding check against chunk passages
                    │
                    ▼
     [ Structured Synthesized Response ]
          ├── Grounded Policy Analysis & Markdown Synthesis
          ├── Official Page Citations (Year, Chapter, Section, Page #)
          └── Dynamic Visualizations (Interactive Recharts Line / Bar Charts)
```

---

## ✨ Key Features

### 🔬 1. User Intelligence Workspace
- **Multi-Turn Conversational Research**: Context-aware chat with conversation memory and active survey-year filtering pills.
- **Strict Grounding & Official Citations**: Every claim links back to the exact **Survey Year, Chapter, Section, and Page Number** with interactive source preview modals.
- **Dynamic Macroeconomic Charts**: Automatic generation of interactive Line and Bar charts via **Recharts** for time-series economic indicators (GDP growth, fiscal deficit, inflation, Capex).
- **Research Studio**: One-click multi-year comparative analyses across preset thematic briefs (*Macro Growth & GDP*, *Fiscal Policy & Inflation*, *Sectoral GVA*, *External Sector & Forex*) or custom user-defined research topics.
- **Saved Policy Reports Library**: Bookmark findings, review structured policy briefs, and export analyses directly to Markdown.
- **Zero Math Hallucination**: Growth rates, compound annual growth rates (CAGR), and percentage point variances are evaluated using a deterministic Python calculation tool rather than LLM guesses.

### 🛡️ 2. Admin Document Ingestion Studio
- **Year-Tagged Document Processing**: Upload official Union Economic Survey PDFs with metadata tagging (`Year`, `Volume`, `Title`).
- **Page-Aware Structure Chunking**: Accurately parses long-form official documents while preserving exact page boundaries and table contents.
- **Local BGE-M3 Embeddings**: 1024-dimensional dense vectors generated locally on CPU/GPU using `BAAI/bge-m3` — **$0 API embedding costs**.
- **Real-Time Pipeline Monitoring**: Visual progress indicators, chunk statistics, and full document lifecycle management (delete/re-index).

### 🔐 3. Enterprise Security & Access Control
- **Supabase Authentication**: Secure user registration and session management.
- **Role-Based Access Control (RBAC)**: Distinct permissions for `admin` (upload, parse, delete surveys) vs. `researcher` / `user` (chat, research, save reports).

---

## 🤖 Claude Agent Tools

The autonomous agent employs specialized tools to gather, verify, and calculate findings before synthesizing responses:

| Tool | Purpose | Description |
|---|---|---|
| `search_surveys` | Semantic Vector Search | Searches Supabase HNSW pgvector database with optional year and chapter filters. |
| `compare_years` | Cross-Year Alignment | Extracts and compares a specific macroeconomic metric across 2+ survey years. |
| `get_indicator` | Macroeconomic Lookup | Retrieves key official statistics (Real GDP, CPI Inflation, Fiscal Deficit, Forex Reserves). |
| `calculate` | Deterministic Math Engine | Evaluates growth rates, CAGR, ratios, and percentage differences safely without hallucination. |
| `verify_sources` | Fact Verification | Cross-verifies generated claims against raw indexed document chunks. |

---

## 📁 Repository Structure

```text
India-Economic-Survey-Intelligence-Platform/
├── backend/
│   ├── app/
│   │   ├── agents/            # Claude tool-calling agent loop & system prompts
│   │   ├── models/            # SQLAlchemy / Pydantic models
│   │   ├── rag/               # BGE-M3 local embedder & Supabase pgvector retriever
│   │   ├── routers/           # FastAPI routers (auth, admin, chat, reports, indicators)
│   │   ├── schemas/           # Request and response Pydantic schemas
│   │   ├── services/          # Supabase RBAC auth, PDF parsing, chunking, storage
│   │   ├── tools/             # Agent tools (search, compare, indicator, calculate, verify)
│   │   ├── config.py          # Application configuration and settings
│   │   ├── main.py            # FastAPI application entry point
│   │   └── supabase_client.py # Supabase client initialization
│   ├── .env.example           # Backend environment template
│   ├── Dockerfile             # Backend container definition
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/        # UserChat, ResearchMode, AdminDashboard, EconomicChart, SavedReports
│   │   ├── context/           # AuthContext (Supabase Auth & RBAC State)
│   │   ├── api.js             # Centralized backend API client
│   │   ├── App.jsx            # Main dashboard shell & navigation sidebar
│   │   ├── index.css          # Economic Observatory design system
│   │   └── supabaseClient.js  # Supabase frontend client
│   ├── .env.example           # Frontend environment template
│   ├── Dockerfile             # Frontend container definition
│   └── package.json           # Frontend dependencies & scripts
├── supabase/
│   └── migrations/
│       └── 002_economic_survey_schema.sql  # Full DB schema, pgvector, HNSW index & RPCs
├── docker-compose.yml         # Multi-container orchestration
├── .gitignore
└── README.md
```

---

## ⚡ Quickstart Guide

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** & `npm`
- **Supabase Account** (Free tier supported)
- **Anthropic API Key** (Claude 3.5 Sonnet / Claude 3.5 Haiku)

---

### 1. Database Setup (Supabase)

1. Create a project on [Supabase](https://supabase.com).
2. Open the **SQL Editor** in your Supabase dashboard.
3. Run the complete migration script located at [`supabase/migrations/002_economic_survey_schema.sql`](supabase/migrations/002_economic_survey_schema.sql).
   - This sets up `pgvector`, tables (`documents`, `document_chunks`, `chat_conversations`, `saved_reports`), HNSW indexing, and search RPC functions.
4. *(Optional)* To promote a registered user to **Admin**, execute:
   ```sql
   UPDATE user_profiles SET role = 'admin' WHERE email = 'your-email@domain.com';
   ```

---

### 2. Environment Configuration

#### Backend Configuration (`backend/.env`):
Create a `.env` file in `backend/` (or copy `backend/.env.example`):
```ini
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_SERVICE_KEY=your-supabase-service-role-key

EMBEDDING_MODEL=BAAI/bge-m3
GENERATION_BACKEND=claude
ANTHROPIC_API_KEY=sk-ant-api03-...
CLAUDE_MODEL=claude-haiku-4-5-20251001

TOP_K=3
CHUNK_SIZE=700
CHUNK_OVERLAP=100
```

#### Frontend Configuration (`frontend/.env`):
Create a `.env` file in `frontend/` (or copy `frontend/.env.example`):
```ini
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-anon-key
```

---

### 3. Local Development Setup

#### Start Backend:
```bash
cd backend

# Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```
- **API Docs (Swagger UI):** [http://localhost:8000/docs](http://localhost:8000/docs)
- **API Alternative Docs (ReDoc):** [http://localhost:8000/redoc](http://localhost:8000/redoc)

#### Start Frontend:
```bash
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
- **Web App:** [http://localhost:5173](http://localhost:5173)

---

### 4. Running with Docker Compose

To spin up the entire platform (Backend + Frontend) in isolated containers:

```bash
# Make sure .env values are configured
docker compose up --build
```

- **Frontend:** [http://localhost:5173](http://localhost:5173)
- **Backend API:** [http://localhost:8000](http://localhost:8000)

---

## 📡 Key API Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/chat` | Main multi-turn AI research chat & agent execution | Authenticated |
| `POST` | `/api/reports/generate` | Generates thematic deep research briefs | Authenticated |
| `GET` | `/api/reports` | Fetches user's saved policy reports | Authenticated |
| `POST` | `/api/reports` | Saves research briefs to user library | Authenticated |
| `DELETE` | `/api/reports/{id}` | Deletes a saved report | Authenticated |
| `GET` | `/api/indicators` | Retrieves key macroeconomic indicators | Public / Auth |
| `POST` | `/api/admin/upload` | Ingests and indexes economic survey PDF | **Admin Only** |
| `GET` | `/api/admin/surveys` | Lists all indexed surveys and chunk counts | **Admin Only** |
| `DELETE` | `/api/admin/surveys/{id}` | Deletes a survey and its vector embeddings | **Admin Only** |
| `GET` | `/api/auth/me` | Fetches current user profile and role | Authenticated |

---

## 🛠️ Technology Stack

- **Backend:** FastAPI, Python 3.11+, Pydantic v2, Uvicorn, SQLAlchemy
- **Vector Search & Database:** Supabase PostgreSQL, `pgvector`, HNSW Indexing
- **Local Embeddings:** HuggingFace `BAAI/bge-m3` (1024-dimension dense embeddings via PyTorch / Transformers)
- **Agent Intelligence:** Anthropic Claude API (`claude-3-5-sonnet` / `claude-haiku-4-5-20251001`) with native Tool-Calling
- **PDF Extraction:** PyPDF, PDFPlumber (structure-aware and page-aware chunking)
- **Frontend:** React 18, Vite, Lucide Icons, Recharts, React Markdown, Remark GFM
- **Styling:** Custom CSS Economic Observatory Dark Theme
- **DevOps:** Docker, Docker Compose
