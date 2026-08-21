# RAG Project — FastAPI + React + Supabase (pgvector) + HuggingFace / Claude

A full-stack Retrieval-Augmented Generation app powered by **Supabase** (PostgreSQL + `pgvector` + Storage) for cloud vector search and storage, with swappable answer generation:

- **Vector Store & Database**: Supabase (PostgreSQL + `pgvector` extension + HNSW indexing + Storage)
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2` (free, runs locally via HuggingFace `sentence-transformers` — produces 384-dimensional vector embeddings)
- **Generation**: two swappable backends, chosen via `GENERATION_BACKEND`:
  - `local` (default) — `google/flan-t5-base`, free, runs offline on this machine
  - `claude` — Anthropic's Claude API, much stronger answers/reasoning, but needs an API key
- **Backend**: FastAPI (Python SDK `supabase-py`)
- **Frontend**: React (Vite) + Supabase JS Client (`@supabase/supabase-js`)

---

## Architecture

```
Upload doc -> extract text -> chunk -> embed (MiniLM) -> store in Supabase (pgvector + Storage)
Ask question -> embed question -> match_chunks RPC (cosine distance in Supabase)
             -> top-k chunks -> prompt -> flan-t5 / Claude -> answer + sources
```

---

## 1. Supabase Setup (One-time)

1. Create a free project at [supabase.com](https://supabase.com).
2. Go to the **SQL Editor** in your Supabase dashboard, paste the contents of [`supabase/migrations/001_init.sql`](supabase/migrations/001_init.sql), and click **Run**.
   - Enables `vector` extension
   - Creates `documents` and `chunks` tables
   - Creates an **HNSW** index on vector embeddings for fast retrieval
   - Creates the `match_chunks` RPC function
3. *(Optional)* Go to **Storage** in Supabase and create a new bucket named **`documents`** to enable file archiving.
4. Get your credentials from **Project Settings → API**:
   - **Project URL** (`SUPABASE_URL`)
   - **`service_role` key** (`SUPABASE_SERVICE_KEY` — for backend)
   - **`anon` public key** (`VITE_SUPABASE_ANON_KEY` — for frontend)

---

## 2. Configuration (.env)

### Backend (`backend/.env`):
```bash
SUPABASE_URL=https://xyzcompany.supabase.co
SUPABASE_SERVICE_KEY=eyJhbGciOi...

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
GENERATION_BACKEND=local
GENERATION_MODEL=google/flan-t5-base

# If using GENERATION_BACKEND=claude
ANTHROPIC_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-haiku-4-5-20251001

TOP_K=4
CHUNK_SIZE=800
CHUNK_OVERLAP=120
```

### Frontend (`frontend/.env`):
```bash
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://xyzcompany.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOi...
```

---

## 3. Running the Project

### Option A: Local Development (Recommended)

#### Backend:
```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API Docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

#### Frontend:
```bash
cd frontend
npm install
npm run dev
```
- Web App: http://localhost:5173

---

### Option B: Docker Compose

```bash
docker compose up --build
```

---

## How it works

1. **Upload** — `POST /documents` accepts a `.txt`, `.md`, or `.pdf` file, extracts text, splits it into overlapping chunks (`app/chunking.py`), embeds each chunk with MiniLM (384 dimensions), and stores rows in Supabase's `chunks` table via `supabase-py`. The raw file is also archived to Supabase Storage.
2. **Ask** — `POST /chat` embeds the question, calls Supabase's `match_chunks` RPC function using pgvector cosine distance `<=>`, retrieves the top-k chunks, builds a grounded prompt, and generates an answer via Flan-T5 or Claude. Source chunks and similarity scores are returned alongside the answer.
3. **List/Delete** — `GET /documents`, `DELETE /documents/{id}` for managing documents and their associated chunks.
