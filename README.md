# 🇮🇳 India Economic Survey Intelligence Platform

An enterprise-grade Retrieval-Augmented Generation (RAG) platform for official Indian Economic Surveys. Built with **FastAPI**, **React**, **Supabase (pgvector + Auth + Storage)**, local **BAAI/bge-m3** embeddings, and an autonomous **Claude Tool-Calling Agent**.

---

## 🏛️ System Architecture

```text
Admin Upload (PDF + Year) ──► Supabase Storage ──► Page-Aware Structure Chunking
                                                            │
                                                     BAAI/bge-m3 (1024-dim)
                                                            ▼
                                              Supabase PostgreSQL (HNSW pgvector)
                                                            │
User Research Query ──────► Claude Tool-Calling Agent ◄─────┘
(Chat / Research Studio)            │
                                    ├── search_surveys
                                    ├── compare_years
                                    ├── get_indicator
                                    ├── calculate (Deterministic Math)
                                    └── verify_sources (Fact Verification)
                                            │
                                            ▼
                     Grounded Answer + Official Page Citations + Recharts Graph
```

---

## ✨ Features

### 🛡️ Admin Portal
- **Year-Tagged Uploads**: Upload official Economic Survey PDFs by year (e.g. `2024-25`, `2023-24`) and volume.
- **Page-Aware Ingestion**: Automatically extracts text, chapters, sections, and tables while preserving exact page numbers.
- **Local BGE-M3 Indexing**: 1024-dimensional dense vector embeddings generated locally (**100% free**, zero API costs).
- **Document Management**: Monitor indexing progress in real-time, view chunk stats, and manage/delete surveys.

### 🔬 User Intelligence Workspace
- **Conversational Research Chat**: Multi-turn chat with conversation history and year-filtering pills.
- **Official Page Citations**: Every claim links to the exact **Survey Year, Chapter, Section, and Page Number**.
- **Dynamic Data Visualizations**: Automatic Line and Bar charts rendered via **Recharts** for macroeconomic trends.
- **Research Studio**: Deep multi-step comparative analysis across preset themes (GDP/Capex, Inflation/Fiscal, Sectoral GVA, External Trade).
- **Saved Reports Library**: Bookmark research findings, view formatted policy briefs, and export to Markdown.
- **Hallucination Prevention**: Math calculations (growth rates, CAGR, deltas) executed via safe deterministic code rather than LLM guessing.

---

## 📁 Repository Structure

```text
rag-project/
├── backend/
│   ├── app/
│   │   ├── agents/          # Claude tool-calling agent loop
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── rag/             # BGE-M3 embeddings & Supabase vector retriever
│   │   ├── routers/         # auth, admin, chat, reports, indicators
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # Supabase Auth RBAC, PDF parsing, Storage
│   │   ├── tools/           # search, compare, indicator, calculate, verify
│   │   ├── config.py        # Settings configuration
│   │   ├── main.py          # FastAPI application entry point
│   │   └── supabase_client.py
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # UserChat, AdminDashboard, ResearchMode, SavedReports, etc.
│   │   ├── context/         # AuthContext (Supabase Auth & RBAC)
│   │   ├── api.js           # API client
│   │   ├── App.jsx          # Main dashboard layout & sidebar navigation
│   │   ├── index.css        # Economic observatory design system
│   │   └── supabaseClient.js
│   ├── .env.example
│   └── package.json
├── supabase/
│   └── migrations/
│       └── 002_economic_survey_schema.sql
├── .gitignore
├── docker-compose.yml
└── README.md
```

---

## ⚡ Quick Setup Guide

### 1. Supabase Database Migration
1. Go to your [Supabase Dashboard](https://supabase.com/dashboard) → **SQL Editor**.
2. Run [`supabase/migrations/002_economic_survey_schema.sql`](supabase/migrations/002_economic_survey_schema.sql). This is self-contained and sets up the pgvector extension, tables, HNSW indexes, auth triggers, and search RPCs.
3. *(Optional)* To promote a registered user to **Admin**, run in the SQL Editor:
   ```sql
   UPDATE user_profiles SET role = 'admin' WHERE email = 'your-email@domain.com';
   ```

---

### 2. Environment Variables

#### Backend (`backend/.env`):
```ini
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_SERVICE_KEY=your-supabase-service-role-key

EMBEDDING_MODEL=BAAI/bge-m3
GENERATION_BACKEND=claude
ANTHROPIC_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-haiku-4-5-20251001

TOP_K=3
CHUNK_SIZE=700
CHUNK_OVERLAP=100
```

#### Frontend (`frontend/.env`):
```ini
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://your-project-ref.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-anon-key
```

---

### 3. Run Locally

#### Backend:
```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
* Interactive API Docs: `http://localhost:8000/docs`
* Health Check: `http://localhost:8000/health`

#### Frontend:
```bash
cd frontend
npm install
npm run dev
```
* Web Application: `http://localhost:5173`

---

## 🤖 Claude Agent Tools

| Tool | Purpose |
|---|---|
| `search_surveys` | Semantic similarity search across surveys with year/chapter filters |
| `compare_years` | Aligns data points for a specific metric across multiple survey years |
| `get_indicator` | Direct retrieval of major macroeconomic indicators (GDP, CPI, Fiscal Deficit, Forex) |
| `calculate` | Deterministic math evaluation (percentages, CAGR, deltas) to prevent math hallucinations |
| `verify_sources` | Cross-checks generated claims against exact database chunk passages |

---

## 📄 License
This project is open-source under the MIT License.
