# 🇮🇳 India Economic Survey Intelligence Platform

A full-stack economic intelligence & analytical RAG platform for Indian Economic Surveys, powered by **FastAPI**, **React + Recharts**, **Supabase (pgvector + Auth + Storage)**, **BAAI/bge-m3** local embeddings, and an autonomous **Claude Tool-Calling Agent**.

---

## 🌟 Key Architecture & Features

```
Admin Upload (PDF + Year) ──► Supabase Storage ──► Page-Aware Structure Chunking
                                                            │
                                                     BAAI/bge-m3 (1024-dim)
                                                            ▼
                                              Supabase PostgreSQL (HNSW pgvector)
                                                            │
User Research Query ──► Claude Tool-Calling Agent ◄─────────┘
   (Multi-Turn / Studio)         │
                                 ├── search_surveys
                                 ├── compare_years
                                 ├── get_indicator
                                 ├── calculate (Math)
                                 └── verify_sources
                                         │
                                         ▼
                     Answer + Verified Page Citations + Recharts Visualizations
```

- **Domain & Ingestion**: Page-by-page PDF extraction preserving exact page numbers, chapter titles, sections, and tables (`pdfplumber`).
- **Embeddings**: Local `BAAI/bge-m3` (1024-dimensional dense vectors with asymmetric query instruction, 100% free/offline).
- **Database & Retrieval**: Supabase PostgreSQL with HNSW cosine similarity index & `match_survey_chunks` RPC filtering by year/chapter.
- **Agent Intelligence**: Token-budgeted Anthropic Claude Agent with autonomous tool calling, deterministic math evaluation, and Recharts JSON generation.
- **RBAC & Security**: Supabase Auth integration with `admin` (upload/manage) vs `user` (research/chat) permissions.
- **Frontend Dashboard**: React + Vite, dynamic Recharts (Line/Bar graphs), Research Studio, Saved Reports library, and exact page citations.

---

## 🚀 Quick Start Guide

### 1. Database Setup (Supabase)

1. Open your [Supabase Dashboard](https://supabase.com/dashboard) → **SQL Editor**.
2. Run [`supabase/migrations/002_economic_survey_schema.sql`](supabase/migrations/002_economic_survey_schema.sql).
3. *(Optional)* To promote a registered user to **Admin**, run in the SQL Editor:
   ```sql
   UPDATE user_profiles SET role = 'admin' WHERE email = 'your-email@domain.com';
   ```

---

### 2. Environment Configuration

#### Backend (`backend/.env`):
```ini
SUPABASE_URL=https://your-project.supabase.co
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
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-anon-key
```

---

### 3. Run the Platform

#### Backend:
```bash
cd backend
# Activate virtual environment
venv\Scripts\activate   # Windows
# source venv/bin/activate # macOS/Linux

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

#### Frontend:
```bash
cd frontend
npm install
npm run dev
```
- Web Application: http://localhost:5173

---

## 🧭 Platform Views

| View | Access | Description |
|---|---|---|
| **💬 Research Chat** | All Users | Conversational intelligence, year filters, Recharts graphs, citations drawer, and 1-click report saving |
| **🔬 Research Studio** | All Users | Deep multi-year synthesis across preset themes (GDP/Capex, Inflation/Fiscal, Sectoral GVA, External Trade) |
| **📚 Saved Reports** | Registered Users | Personal research library with markdown export and report reader |
| **🛡️ Admin Portal** | Admin Only | Year-tagged survey upload (`2024-25`, `2023-24`, etc.), background indexing monitor, and document manager |
