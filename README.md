# 🇮🇳 India Economic Survey Intelligence Platform

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3+-61DAFB.svg?style=flat-square&logo=react&logoColor=black)](https://react.dev)
[![Supabase](https://img.shields.io/badge/Supabase-pgvector%20%2B%20Auth-3ECF8E.svg?style=flat-square&logo=supabase&logoColor=white)](https://supabase.com)
[![Embeddings](https://img.shields.io/badge/Embeddings-BAAI%2Fbge--m3%20(1024--dim)-FF6F00.svg?style=flat-square&logo=huggingface&logoColor=white)](https://huggingface.co/BAAI/bge-m3)
[![LLM Agent](https://img.shields.io/badge/Agent-Claude%20Tool--Calling-D97706.svg?style=flat-square&logo=anthropic&logoColor=white)](https://anthropic.com)
[![Vite](https://img.shields.io/badge/Vite-5.4+-646CFF.svg?style=flat-square&logo=vite&logoColor=white)](https://vitejs.dev)
[![Docker](https://img.shields.io/badge/Docker-Compose%20Ready-2496ED.svg?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)

An enterprise-grade, full-stack **Retrieval-Augmented Generation (RAG)** and **Autonomous Agent Platform** engineered for deep macroeconomic policy research, comparative time-series analysis, and empirical verification across official **Indian Economic Surveys**.

The platform couples **local high-dimensional dense vector embeddings (`BAAI/bge-m3`)**, **Supabase PostgreSQL with HNSW `pgvector` indexing**, an autonomous **Claude Tool-Calling Agent Loop**, and an interactive **Financial Observatory UI** built in React.

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Key Features & Differentiators](#-key-features--differentiators)
- [System Architecture](#-system-architecture)
- [Autonomous Claude Agent Engine](#-autonomous-claude-agent-engine)
- [Platform Interface & User Experience](#-platform-interface--user-experience)
- [Technology Stack](#-technology-stack)
- [Repository Structure](#-repository-structure)
- [Database Schema & Vector Search](#-database-schema--vector-search)
- [Step-by-Step Installation & Quickstart](#-step-by-step-installation--quickstart)
  - [Prerequisites](#prerequisites)
  - [1. Supabase Database Setup](#1-supabase-database-setup)
  - [2. Environment Configuration](#2-environment-configuration)
  - [3. Local Development (Backend + Frontend)](#3-local-development)
  - [4. Docker Compose Deployment](#4-docker-compose-deployment)
- [REST API Reference](#-rest-api-reference)
- [Sample Research Queries](#-sample-research-queries)
- [Deterministic Calculation Engine](#-deterministic-calculation-engine)
- [Configuration Matrix](#-configuration-matrix)
- [Troubleshooting & FAQ](#-troubleshooting--faq)
- [Contributing & License](#-contributing--license)

---

## 🌐 Overview

The **Union Economic Survey of India** is the Government's flagship annual economic document, spanning hundreds of pages of complex policy commentary, statistical appendices, sectoral GVA shifts, and fiscal trends. Traditional search methods fail to correlate metrics across consecutive fiscal years or evaluate growth rates accurately without arithmetic errors.

**India Economic Survey Intelligence Platform** resolves these limitations by providing:
1. **100% Free Local Embeddings**: Uses `BAAI/bge-m3` running locally to compute 1024-dimensional vectors with zero API billing overhead.
2. **Page-Accurate Grounding**: Every generated insight cites exact survey year, chapter, section, and page numbers with instant modal previews.
3. **Zero Math Hallucinations**: Mathematical transformations (CAGR, year-on-year variances, fiscal ratios) run through an isolated, deterministic Python math engine.
4. **Autonomous Multi-Tool Reasoning**: The agent dynamically formulates search queries, aligns multi-year metrics, queries canonical indicators, and cross-checks findings before presenting the final brief.
5. **Interactive Macro Visualizations**: Automatically synthesizes time-series data into responsive Recharts line/bar visualizations.

---

## ✨ Key Features & Differentiators

| Capability | Platform Implementation | Traditional RAG / LLM Bots |
|---|---|---|
| **Citation Precision** | Exact **Year, Chapter, Section & Page #** with direct document preview modals | Generic document-level or vague passage references |
| **Arithmetic Integrity** | Isolated **Python Math Tool** for exact CAGR, ratios, deltas & percentages | LLM arithmetic hallucinations & approximate figures |
| **Embedding Efficiency** | **Local `BAAI/bge-m3`** (1024-dim dense vectors) with **$0 API cost** | Costly commercial embedding API per chunk & per search |
| **Vector Search Scale** | **Supabase pgvector with HNSW Indexing** for fast cosine-similarity matching | Flat brute-force search or separate third-party vector DB |
| **Agent Autonomy** | **Iterative Claude Tool-Calling Loop** with multi-step search & self-verification | Single-pass naive prompt stuffing without validation |
| **Comparative Analytics** | Multi-year alignment studio with automated delta calculations | Requires manual reading and manual cross-referencing |
| **Security & Access** | **Supabase Auth + Role-Based Access Control (Admin vs Researcher)** | Unauthenticated or single-tier access |
| **Macro Visualization** | Native **Recharts** chart synthesis for time-series economic indicators | Pure unstructured text output |

---

## 🏛️ System Architecture

### End-to-End Ingestion & Agent Query Lifecycle

```mermaid
flowchart TD
    subgraph Admin_Pipeline["1. Admin Document Ingestion Pipeline"]
        PDF["Official Survey PDF\n(e.g., 2023-24 Vol 1)"] --> PDFExtract["PyPDF / PDFPlumber Extraction\n(Text, Tables, Structure)"]
        PDFExtract --> Chunking["Page-Aware Semantic Chunking\n(700 tokens, 100 overlap, Metadata)"]
        Chunking --> LocalEmbed["Local BAAI/bge-m3 Model\n(1024-dim Dense Vector)"]
        LocalEmbed --> PGVector[("Supabase PostgreSQL\n(pgvector + HNSW Index)")]
    end

    subgraph Agent_Loop["2. Autonomous Claude Agent Loop"]
        UserQuery["User Research Query\n(Chat / Research Studio)"] --> Agent["Claude Tool-Calling Agent\n(claude-haiku / claude-3-5-sonnet)"]
        Agent -->|Tool Call| ToolRouter{Tool Dispatcher}
        ToolRouter -->|search_surveys| PGVector
        ToolRouter -->|compare_years| CompLogic["Multi-Year Aligner"]
        ToolRouter -->|get_indicator| MacroStore["Canonical Indicators"]
        ToolRouter -->|calculate| MathEngine["Deterministic Python Evaluator"]
        ToolRouter -->|verify_sources| Verifier["Source Grounding Engine"]
        PGVector -.->|Vector Results| ToolRouter
        CompLogic -.->|Comparative Series| ToolRouter
        MacroStore -.->|Official Metrics| ToolRouter
        MathEngine -.->|Exact Math Values| ToolRouter
        Verifier -.->|Grounding Status| ToolRouter
        ToolRouter --> Agent
    end

    subgraph Synthesis_Output["3. User Presentation & Observatory UI"]
        Agent --> StructuredOutput["Synthesized Policy Brief"]
        StructuredOutput --> MarkdownView["Rich Markdown Synthesis"]
        StructuredOutput --> Citations["Page-Level Source Badges\n(Year, Chapter, Page #)"]
        StructuredOutput --> DynamicCharts["Interactive Recharts\n(GDP, Deficit, Capex Trends)"]
    end
```

### Ingestion Flow Details
1. **Document Upload**: Admins upload Union Economic Survey PDFs via the Admin Dashboard.
2. **Structural Extraction**: `pdfplumber` and `pypdf` extract structural elements, chapter headers, tables, and page boundaries.
3. **Metadata-Tagged Chunking**: Text is chunked (default: 700 characters, 100 character overlap) while strictly retaining `survey_id`, `year`, `page_number`, `chapter_title`, `section_title`, and `is_table` flags.
4. **Vector Generation**: Text chunks are embedded locally using `sentence-transformers` with `BAAI/bge-m3` into 1024-dimensional vectors.
5. **Database Storage**: Vectors and metadata are committed to Supabase PostgreSQL, indexed using `HNSW (vector_cosine_ops)` for sub-millisecond retrieval.

---

## 🤖 Autonomous Claude Agent Engine

The agent uses Anthropic's tool-calling protocol. Instead of guessing data, it dynamically decides which tools to invoke, analyzes the retrieved context, conducts necessary arithmetic operations, and generates grounded policy intelligence.

```
                    ┌───────────────────────────────────────┐
                    │      User Economic Query Received     │
                    └───────────────────┬───────────────────┘
                                        │
                                        ▼
                    ┌───────────────────────────────────────┐
                    │ Claude System Prompt + Tool Catalogs  │
                    └───────────────────┬───────────────────┘
                                        │
                    ┌───────────────────┴───────────────────┐
                    ▼                                       ▼
        [ Direct Explanation ]                  [ Tool Execution Needed ]
                    │                                       │
                    │               ┌───────────────────────┴───────────────────────┐
                    │               ▼                                               ▼
                    │    ┌────────────────────┐                           ┌────────────────────┐
                    │    │   search_surveys   │                           │    compare_years   │
                    │    └─────────┬──────────┘                           └─────────┬──────────┘
                    │              │                                                │
                    │    ┌─────────┴──────────┐                           ┌─────────┴──────────┐
                    │    │   get_indicator    │                           │     calculate      │
                    │    └─────────┬──────────┘                           └─────────┬──────────┘
                    │              │                                                │
                    │              └───────────────────────┬────────────────────────┘
                    │                                      │
                    │                                      ▼
                    │                         ┌──────────────────────────┐
                    │                         │      verify_sources      │
                    │                         └────────────┬─────────────┘
                    │                                      │
                    │                                      ▼
                    │                         ┌──────────────────────────┐
                    │                         │  Reasoning & Reflection  │
                    │                         └────────────┬─────────────┘
                    │                                      │
                    └───────────────────┬──────────────────┘
                                        │
                                        ▼
                    ┌───────────────────────────────────────┐
                    │  Synthesized Response + Sources + UI  │
                    └───────────────────────────────────────┘
```

### Agent Tool Catalog

| Tool Name | Parameters | Description |
|---|---|---|
| `search_surveys` | `query` *(str)*, `years` *(list[str])*, `chapters` *(list[str])*, `top_k` *(int)* | Performs semantic vector search across Supabase `survey_chunks` via HNSW cosine similarity. Filters by survey years and chapters. |
| `compare_years` | `indicator_name` *(str)*, `years` *(list[str])* | Extracts and aligns macroeconomic indicators (e.g., GDP Growth, Fiscal Deficit, CPI) across 2+ fiscal years for comparative analysis. |
| `get_indicator` | `name` *(str)*, `year` *(str, optional)* | Fetches canonical macroeconomic data points (GDP, Inflation, Fiscal Deficit, Forex, Sectoral GVA, Capex). |
| `calculate` | `expression` *(str)*, `description` *(str)* | Evaluates mathematical expressions (CAGR, year-on-year % change, basis points, multipliers) through deterministic Python code. |
| `verify_sources` | `claims` *(list[str])*, `chunk_ids` *(list[int])* | Audits drafted statements against indexed document chunks to ensure 100% source grounding. |

---

## 🖥️ Platform Interface & User Experience

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│ 🇮🇳 INDIA ECONOMIC SURVEY INTELLIGENCE PLATFORM                         👤 Researcher (User) │
├──────────────┬──────────────────────────────────────────────────────────────────────────────┤
│ 📊 Chat Mode │  [Active Filters: 🏷️ 2024-25  🏷️ 2023-24  🏷️ 2022-23]                        │
│ 🔬 Research  ├──────────────────────────────────────────────────────────────────────────────┤
│ 📑 Reports   │  💬 USER: Compare real GDP growth and fiscal deficit from 2021-22 to 2023-24 │
│ ⚙️ Admin     │                                                                              │
│              │  🤖 AGENT:                                                                   │
│              │  ### Macroeconomic Trend Analysis (2021-22 to 2023-24)                       │
│              │  India's Real GDP expanded steadily, supported by strong capital expenditure │
│              │  while the fiscal consolidation path remained on track:                      │
│              │                                                                              │
│              │  ┌────────────────────────────────────────────────────────────────────────┐  │
│              │  │ 📈 Real GDP Growth (%) vs Fiscal Deficit (% of GDP)                    │  │
│              │  │    [ 2021-22: 9.1% | 6.7% ] ──► [ 2022-23: 7.2% | 6.4% ] ──► [ 2023-24]│  │
│              │  │    ■ Real GDP Growth (%)    ● Fiscal Deficit (% of GDP)                │  │
│              │  └────────────────────────────────────────────────────────────────────────┘  │
│              │                                                                              │
│              │  📌 Official Citations:                                                      │
│              │  [🏷️ 2023-24 Vol 1 | Ch. 1: State of the Economy | Page 12]                 │
│              │  [🏷️ 2022-23 Vol 1 | Ch. 2: Fiscal Developments | Page 45]                  │
│              │  [🏷️ 2021-22 Vol 1 | Ch. 1: Macroeconomic Overview | Page 8]                │
├──────────────┴──────────────────────────────────────────────────────────────────────────────┤
│ 💡 Quick Topics: [Real GDP Trajectory] [Inflation Dynamics] [Capex Surge] [External Debt]    │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

1. **User Research Chat**:
   - Conversational exploration with multi-turn history.
   - Interactive year pills to filter retrieval by specific Economic Survey releases.
   - Interactive source preview modals showing exact excerpted paragraphs and page numbers.
   - Dynamic charts rendering alongside synthesized policy commentary.
2. **Thematic Research Studio**:
   - One-click research brief generation across predefined themes (*Macro Growth & GDP*, *Fiscal Policy & Inflation*, *Sectoral GVA*, *External Sector & Forex*) or custom user-defined research topics.
   - Multi-year alignment and delta evaluations.
3. **Saved Policy Reports Library**:
   - Bookmark, manage, and review synthesized research briefs.
   - Single-click Markdown and structured export.
4. **Admin Document Ingestion Studio**:
   - Upload official Union Economic Survey PDFs with metadata tagging (`Year`, `Volume`, `Title`).
   - Real-time ingestion progress monitoring and chunk vectorization.
   - Document lifecycle management (delete document, purge chunks, re-index).

---

## 🛠️ Technology Stack

### Backend
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.10+)
- **LLM Reasoning**: [Anthropic Claude](https://www.anthropic.com/) (`claude-haiku-4-5-20251001` / `claude-3-5-sonnet-20241022`) via native Tool-Calling API
- **Embeddings**: [Hugging Face Transformers / Sentence-Transformers](https://huggingface.co/BAAI/bge-m3) with `BAAI/bge-m3` (1024 dimensions, dense representations, 100% free local execution)
- **PDF Extraction**: `pdfplumber` and `pypdf` for structure-aware parsing
- **Data Validation & Settings**: [Pydantic v2](https://docs.pydantic.dev/) and `pydantic-settings`
- **Server**: [Uvicorn](https://www.uvicorn.org/) ASGI

### Database & Vector Storage
- **Database**: [Supabase](https://supabase.com/) PostgreSQL
- **Vector Engine**: `pgvector` extension with **HNSW Indexing** (`vector_cosine_ops`)
- **Authentication**: Supabase Auth (JWT session handling & Role-Based Access Control)

### Frontend
- **Framework**: [React 18](https://react.dev/) + [Vite 5](https://vitejs.dev/)
- **Charts & Data Viz**: [Recharts](https://recharts.org/)
- **Icons**: [Lucide React](https://lucide.dev/)
- **Markdown & Math**: `react-markdown`, `remark-gfm`
- **Styling**: Tailored Dark Theme CSS (Financial & Economic Observatory aesthetic)

### DevOps & Infrastructure
- **Containers**: Docker & Docker Compose
- **Caching**: Local PyTorch / HuggingFace model cache volume (`hf_cache`)

---

## 📁 Repository Structure

```text
India-Economic-Survey-Intelligence-Platform/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   └── claude_agent.py      # Autonomous Claude tool-calling agent loop
│   │   ├── models/
│   │   │   └── __init__.py          # Database / ORM definitions
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── embedder.py          # BAAI/bge-m3 local embedding model loader
│   │   │   └── retriever.py         # Supabase pgvector cosine search & RPC caller
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── admin.py             # Survey PDF upload, chunking, status & deletion
│   │   │   ├── auth.py              # User authentication & RBAC profile retrieval
│   │   │   ├── chat.py              # Conversational research & agent execution
│   │   │   ├── indicators.py        # Macroeconomic key indicator lookup
│   │   │   └── reports.py           # Saved policy reports CRUD & generation
│   │   ├── schemas/
│   │   │   └── __init__.py          # Pydantic request/response validation schemas
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py      # Supabase JWT validation & role verification
│   │   │   ├── chunking_service.py  # Page-aware structural PDF chunker
│   │   │   ├── pdf_service.py       # PDF text and table extractor
│   │   │   └── storage_service.py   # Document storage and persistence
│   │   ├── tools/
│   │   │   ├── __init__.py          # Tool schema catalogs & execution dispatcher
│   │   │   ├── calculate.py         # Deterministic mathematical calculation tool
│   │   │   ├── compare_years.py     # Multi-year comparative analysis tool
│   │   │   ├── get_indicator.py     # Macroeconomic canonical indicator tool
│   │   │   ├── search_surveys.py    # Semantic survey search tool
│   │   │   └── verify_sources.py    # Claim fact-checking & citation verification tool
│   │   ├── config.py                # Pydantic application settings & env loaders
│   │   ├── main.py                  # FastAPI application entry point & CORS config
│   │   └── supabase_client.py       # Supabase service-role client initializer
│   ├── .env.example                 # Backend environment variable template
│   ├── Dockerfile                   # Backend production container definition
│   └── requirements.txt             # Python backend dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AdminDashboard.jsx   # Ingestion studio, PDF upload & chunk monitor
│   │   │   ├── AuthModal.jsx        # Sign-in / Sign-up modal dialog
│   │   │   ├── EconomicChart.jsx    # Interactive Recharts line & bar components
│   │   │   ├── FormattedOutput.jsx  # Markdown parser with citations & chart render
│   │   │   ├── ResearchMode.jsx     # Preset thematic & multi-year research studio
│   │   │   ├── SavedReports.jsx     # Saved policy briefs library & export manager
│   │   │   └── UserChat.jsx         # Multi-turn conversational research workspace
│   │   ├── context/
│   │   │   └── AuthContext.jsx      # Supabase Auth provider & RBAC state store
│   │   ├── api.js                   # Axios / fetch client for backend endpoints
│   │   ├── App.jsx                  # Main dashboard shell & sidebar navigation
│   │   ├── index.css                # Custom Observatory dark design system
│   │   ├── main.jsx                 # React root entry point
│   │   └── supabaseClient.js        # Supabase browser client initialization
│   ├── .env.example                 # Frontend environment variable template
│   ├── Dockerfile                   # Frontend production container definition
│   ├── index.html                   # Application HTML shell
│   ├── package.json                 # Frontend dependencies & npm scripts
│   └── vite.config.js               # Vite bundler configuration
├── supabase/
│   └── migrations/
│       └── 002_economic_survey_schema.sql  # Complete DB schema, pgvector, HNSW index & RPCs
├── docker-compose.yml               # Multi-container orchestration definition
├── .gitignore                       # Git ignore rules
└── README.md                        # Project documentation
```

---

## 🗄️ Database Schema & Vector Search

The platform uses Supabase PostgreSQL with the `vector` extension enabled.

```mermaid
erDiagram
    surveys ||--o{ survey_chunks : "contains (CASCADE)"
    auth_users ||--|| user_profiles : "extends (1:1)"
    auth_users ||--o{ chat_sessions : "owns"
    chat_sessions ||--o{ chat_messages : "contains (CASCADE)"
    auth_users ||--o{ saved_reports : "saves"

    surveys {
        bigint id PK
        text year
        text title
        text volume
        text storage_path
        int total_pages
        int num_chunks
        text status
        timestamptz created_at
    }

    survey_chunks {
        bigint id PK
        bigint survey_id FK
        text year
        int page_number
        text chapter_title
        text section_title
        int chunk_index
        text text
        vector_1024 embedding
        boolean is_table
        timestamptz created_at
    }

    user_profiles {
        uuid id PK,FK
        text email
        text role
        timestamptz created_at
    }

    chat_sessions {
        uuid id PK
        uuid user_id FK
        text title
        timestamptz created_at
        timestamptz updated_at
    }

    chat_messages {
        uuid id PK
        uuid session_id FK
        text role
        text content
        jsonb sources
        jsonb chart_data
        timestamptz created_at
    }

    saved_reports {
        uuid id PK
        uuid user_id FK
        text title
        text summary
        text content
        text_array year_coverage
        timestamptz created_at
    }
```

### High-Performance Vector Similarity Search Function (`match_survey_chunks`)

```sql
CREATE OR REPLACE FUNCTION match_survey_chunks (
    query_embedding  vector(1024),
    match_count      INT DEFAULT 3,
    filter_years     TEXT[] DEFAULT NULL,
    filter_chapters  TEXT[] DEFAULT NULL
)
RETURNS TABLE (
    id             BIGINT,
    survey_id      BIGINT,
    year           TEXT,
    page_number    INT,
    chapter_title  TEXT,
    section_title  TEXT,
    chunk_index    INT,
    text           TEXT,
    similarity     FLOAT
)
LANGUAGE sql STABLE
AS $$
    SELECT
        sc.id,
        sc.survey_id,
        sc.year,
        sc.page_number,
        sc.chapter_title,
        sc.section_title,
        sc.chunk_index,
        sc.text,
        1 - (sc.embedding <=> query_embedding) AS similarity
    FROM survey_chunks sc
    WHERE
        (filter_years IS NULL OR sc.year = ANY(filter_years))
        AND
        (filter_chapters IS NULL OR sc.chapter_title = ANY(filter_chapters))
    ORDER BY sc.embedding <=> query_embedding
    LIMIT match_count;
$$;
```

---

## ⚡ Step-by-Step Installation & Quickstart

### Prerequisites
- **Python 3.10+** (Python 3.11 recommended)
- **Node.js 18+** & `npm`
- **Supabase Account** ([supabase.com](https://supabase.com) - Free tier supported)
- **Anthropic API Key** ([console.anthropic.com](https://console.anthropic.com))
- *(Optional)* **Docker & Docker Compose**

---

### 1. Supabase Database Setup

1. Create a new project in the [Supabase Dashboard](https://supabase.com).
2. Navigate to the **SQL Editor** tab in the sidebar.
3. Open and run the migration file [`supabase/migrations/002_economic_survey_schema.sql`](supabase/migrations/002_economic_survey_schema.sql).
   - Enables `vector` extension.
   - Creates all relational tables (`surveys`, `survey_chunks`, `user_profiles`, `chat_sessions`, `chat_messages`, `saved_reports`).
   - Builds the **HNSW index** on 1024-dimension embeddings (`survey_chunks_embedding_hnsw_idx`).
   - Defines the `match_survey_chunks` RPC search function.
   - Sets up automatic user profile creation triggers.
4. Retrieve your API credentials from **Project Settings > API**:
   - `Project URL`
   - `anon / public key`
   - `service_role key` (secret, required for backend admin operations and embeddings bypass)
5. *(Optional - Grant Admin Access)*:
   ```sql
   UPDATE user_profiles 
   SET role = 'admin' 
   WHERE email = 'your-admin-email@domain.com';
   ```

---

### 2. Environment Configuration

#### Backend Configuration (`backend/.env`):
Create `backend/.env` (or copy from `backend/.env.example`):

```ini
# Supabase Connection
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_SERVICE_KEY=your-supabase-service-role-key

# Local Embedding Model (BAAI/bge-m3: 1024-dim, 100% free & local)
EMBEDDING_MODEL=BAAI/bge-m3

# Generation Engine (Anthropic Claude)
GENERATION_BACKEND=claude
ANTHROPIC_API_KEY=sk-ant-api03-your-anthropic-key
CLAUDE_MODEL=claude-haiku-4-5-20251001

# RAG Hyperparameters
TOP_K=3
CHUNK_SIZE=700
CHUNK_OVERLAP=100
```

#### Frontend Configuration (`frontend/.env`):
Create `frontend/.env` (or copy from `frontend/.env.example`):

```ini
# Backend API Base URL
VITE_API_URL=http://localhost:8000

# Supabase Client Credentials
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-anon-public-key
```

---

### 3. Local Development

#### A. Backend Setup

```bash
# Navigate to backend
cd backend

# Create Python virtual environment
python -m venv venv

# Activate virtual environment:
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Windows (CMD):
.\venv\Scripts\activate.bat
# On macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

The backend server is now running at `http://localhost:8000`.
- **Interactive OpenAPI Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Alternative Documentation (ReDoc)**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

> [!NOTE]
> On the first execution, `BAAI/bge-m3` weights (~570 MB) will be downloaded automatically and cached in your local Hugging Face cache directory (`~/.cache/huggingface/hub`). Subsequent startups load instantly.

#### B. Frontend Setup

In a separate terminal window:

```bash
# Navigate to frontend
cd frontend

# Install Node dependencies
npm install

# Start Vite development server
npm run dev
```

The frontend application is now running at `http://localhost:5173`.

---

### 4. Docker Compose Deployment

To build and run the entire full-stack ecosystem (FastAPI Backend + Vite Frontend + Persistent Embedding Cache) in Docker:

```bash
# Ensure root or backend/frontend .env files are populated
docker compose up --build
```

- **Frontend Application**: `http://localhost:5173`
- **Backend API**: `http://localhost:8000`
- **API Docs**: `http://localhost:8000/docs`

To shut down containers:
```bash
docker compose down
```

---

## 📡 REST API Reference

All requests and responses use standard JSON encoding. Authenticated routes require a Bearer token in the `Authorization` header (`Authorization: Bearer <supabase_jwt>`).

### 💬 Chat & Agent Intelligence

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/chat` | `POST` | User | Submits a research query to the Claude Tool-Calling agent loop. Returns synthesized analysis, citations, and optional Recharts data. |

#### Request Payload:
```json
{
  "message": "Analyze the trajectory of capital expenditure from 2021-22 to 2023-24 and its crowding-in effect on private investment.",
  "session_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "years": ["2021-22", "2022-23", "2023-24"]
}
```

#### Response Payload:
```json
{
  "response": "### Capital Expenditure & Private Investment Trends\n\nCentral Government capital expenditure grew by...",
  "sources": [
    {
      "year": "2023-24",
      "chapter": "Fiscal Developments",
      "section": "Capital Expenditure Trends",
      "page": 42,
      "score": 0.887
    }
  ],
  "chart_data": {
    "title": "Central Government Capex Growth (₹ Lakh Crore)",
    "type": "bar",
    "data": [
      {"year": "2021-22", "value": 5.9},
      {"year": "2022-23", "value": 7.4},
      {"year": "2023-24", "value": 9.5}
    ]
  }
}
```

---

### 🔬 Thematic Research & Saved Reports

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/reports/generate` | `POST` | User | Generates a deep thematic policy research brief across multiple years. |
| `/api/reports` | `GET` | User | Lists all saved policy reports belonging to the authenticated user. |
| `/api/reports` | `POST` | User | Saves a synthesized policy report to the user's permanent library. |
| `/api/reports/{id}` | `DELETE` | User | Permanently deletes a saved policy report. |

---

### 📈 Macroeconomic Indicators

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/indicators` | `GET` | Public / User | Retrieves canonical macroeconomic time-series indicators (Real GDP, CPI Inflation, Fiscal Deficit, Forex Reserves). |

---

### 🛡️ Admin Document Ingestion Studio

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/admin/upload` | `POST` | **Admin** | Ingests an official Survey PDF, extracts text/tables, chunks content, generates BGE-M3 embeddings, and stores them in Supabase. |
| `/api/admin/surveys` | `GET` | **Admin** | Lists all indexed Economic Survey documents, status, chunk counts, and total pages. |
| `/api/admin/surveys/{id}` | `DELETE` | **Admin** | Deletes a survey document and cascades vector chunk deletion from `survey_chunks`. |

---

### 🔐 Authentication

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/auth/me` | `GET` | User | Validates Supabase JWT and returns user role (`admin` or `user`) and profile data. |

---

## 💡 Sample Research Queries

Test the intelligence platform with these sample analytical prompts:

### 1. Multi-Year Fiscal Consolidation
```text
"Analyze India's fiscal deficit trajectory between 2020-21 and 2023-24. What primary factors contributed to the fiscal consolidation path, and what was the revenue deficit reduction during this period?"
```

### 2. Capital Expenditure & Growth Multipliers
```text
"How did Central Government Capex evolve from 2021-22 to 2024-25? Calculate the percentage growth from ₹5.9 lakh crore to ₹9.5 lakh crore and explain the crowding-in impact on private investment."
```

### 3. Inflation Dynamics & Monetary Policy
```text
"Compare Headline CPI vs Core Inflation during the 2022-23 and 2023-24 survey years. How did food price supply shocks impact monetary policy stance according to the surveys?"
```

### 4. Sectoral GVA Shifts & Agriculture Resilience
```text
"Detail the sectoral growth rates of Agriculture, Industry, and Services over the last three Economic Surveys. Which sector exhibited the highest resilience post-pandemic?"
```

---

## 🧮 Deterministic Calculation Engine

To prevent LLM hallucination in quantitative economic policy analysis, mathematical evaluations are routed to the deterministic `calculate` tool.

```
       ┌───────────────────────────────────────────────────────────┐
       │   Agent Identifies Required Quantitative Operation        │
       │   e.g. CAGR from ₹5.9L Cr (2021-22) to ₹9.5L Cr (2023-24)  │
       └─────────────────────────────┬─────────────────────────────┘
                                     │
                                     ▼
       ┌───────────────────────────────────────────────────────────┐
       │             calculate(expression, description)            │
       │  expression = "(((9.5 / 5.9) ** (1 / 2)) - 1) * 100"      │
       └─────────────────────────────┬─────────────────────────────┘
                                     │
                                     ▼
       ┌───────────────────────────────────────────────────────────┐
       │          Isolated Python AST Safe Evaluation              │
       │                   Output: 26.89%                          │
       └─────────────────────────────┬─────────────────────────────┘
                                     │
                                     ▼
       ┌───────────────────────────────────────────────────────────┐
       │   Agent Incorporates Exact Math in Synthesized Brief      │
       └───────────────────────────────────────────────────────────┘
```

Supported mathematical operations:
- **Year-over-Year Growth Rates**: `((Value_Current - Value_Previous) / Value_Previous) * 100`
- **Compound Annual Growth Rate (CAGR)**: `(((Value_End / Value_Start) ** (1 / N)) - 1) * 100`
- **Basis Points Difference**: `(Rate_A - Rate_B) * 100`
- **Fiscal Ratios & Percent of GDP**: `(Metric / Nominal_GDP) * 100`

---

## ⚙️ Configuration Matrix

| Variable | Scope | Default Value | Description |
|---|---|---|---|
| `SUPABASE_URL` | Backend | — | Full URL of your Supabase project (e.g. `https://xxx.supabase.co`). |
| `SUPABASE_SERVICE_KEY` | Backend | — | Secret `service_role` key used for vector ingestion and database RPC execution. |
| `EMBEDDING_MODEL` | Backend | `BAAI/bge-m3` | Hugging Face model identifier for local dense vector generation (1024-dim). |
| `GENERATION_BACKEND` | Backend | `claude` | LLM generation provider (`claude` for Anthropic, `local` for offline testing). |
| `ANTHROPIC_API_KEY` | Backend | — | Anthropic API key with tool-calling capabilities. |
| `CLAUDE_MODEL` | Backend | `claude-haiku-4-5-20251001` | Specific Claude model identifier (`claude-haiku-4-5-20251001`, `claude-3-5-sonnet-20241022`). |
| `TOP_K` | Backend | `3` | Number of most similar document chunks retrieved per tool call. |
| `CHUNK_SIZE` | Backend | `700` | Character count per document text chunk during PDF ingestion. |
| `CHUNK_OVERLAP` | Backend | `100` | Character overlap between consecutive chunks to maintain semantic continuity. |
| `VITE_API_URL` | Frontend | `http://localhost:8000` | URL where the FastAPI backend server is reachable. |
| `VITE_SUPABASE_URL` | Frontend | — | Supabase project URL for frontend client authentication. |
| `VITE_SUPABASE_ANON_KEY` | Frontend | — | Supabase anonymous public key for frontend user sign-in/sign-up. |

---

## ❓ Troubleshooting & FAQ

<details>
<summary><b>1. Error: <code>function match_survey_chunks does not exist</code></b></summary>

**Cause:** The Supabase SQL migration script was not executed or failed to create the RPC function.  
**Resolution:** Open the Supabase Dashboard, navigate to the **SQL Editor**, and run the full SQL script from [`supabase/migrations/002_economic_survey_schema.sql`](supabase/migrations/002_economic_survey_schema.sql).
</details>

<details>
<summary><b>2. How do I make a user an Admin?</b></summary>

**Resolution:** In your Supabase SQL editor, run:
```sql
UPDATE user_profiles
SET role = 'admin'
WHERE email = 'your_registered_email@example.com';
```
Log out and log back in on the frontend to refresh the session token with `role: admin`.
</details>

<details>
<summary><b>3. Why are embeddings running locally instead of via an API?</b></summary>

**Reason:** `BAAI/bge-m3` is a premier 1024-dimensional embedding model that supports complex economic and financial semantics. Running locally eliminates per-token API embedding charges and allows offline vector generation.
</details>

<details>
<summary><b>4. How to switch between Claude Haiku and Claude Sonnet?</b></summary>

**Resolution:** In `backend/.env`, adjust the `CLAUDE_MODEL` variable:
- **Fast / Cost-Effective:** `CLAUDE_MODEL=claude-haiku-4-5-20251001`
- **Maximum Depth / Complex Reasoning:** `CLAUDE_MODEL=claude-3-5-sonnet-20241022`
Restart the backend server after making changes.
</details>

<details>
<summary><b>5. CORS errors when calling the API from frontend</b></summary>

**Resolution:** Ensure that `backend/app/main.py` has your frontend origin included in `CORSMiddleware` (defaults to allowing all origins `*` in development mode) and verify `VITE_API_URL` points to `http://localhost:8000`.
</details>

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. **Fork the Repository**
2. **Create a Feature Branch**:
   ```bash
   git checkout -b feature/macro-indicator-enhancement
   ```
3. **Commit Your Changes**:
   ```bash
   git commit -m "feat: add external debt indicator and enhanced visualizer"
   ```
4. **Push to Branch**:
   ```bash
   git push origin feature/macro-indicator-enhancement
   ```
5. **Open a Pull Request**

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for full details.

---

<div align="center">
  <sub>Built with ❤️ for Indian economic policy researchers, data analysts, and policy makers.</sub>
</div>
