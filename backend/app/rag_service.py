"""Retrieval-augmented generation: Supabase pgvector similarity search,
then one of two swappable generation backends:

- "local"  -> free, offline, runs on this machine (HuggingFace flan-t5)
- "claude" -> higher-quality answers via the Anthropic API (needs
              ANTHROPIC_API_KEY, network access, and incurs API usage cost)

Switch via GENERATION_BACKEND in .env / docker-compose.yml.
"""
from functools import lru_cache
from typing import Any

from app.config import settings
from app.embeddings import embed_query
from app import supabase_service

# --- Local generation model (free, offline) ----------------------------


@lru_cache(maxsize=1)
def get_local_model_and_tokenizer():
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

    tokenizer = AutoTokenizer.from_pretrained(settings.generation_model)
    model = AutoModelForSeq2SeqLM.from_pretrained(settings.generation_model)
    return tokenizer, model


def generate_local(prompt: str) -> str:
    tokenizer, model = get_local_model_and_tokenizer()
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
    outputs = model.generate(**inputs, max_new_tokens=256)
    return tokenizer.decode(outputs[0], skip_special_tokens=True).strip()


# --- Claude API generation (better quality, requires API key) ----------


@lru_cache(maxsize=1)
def get_claude_client():
    import anthropic

    if not settings.anthropic_api_key:
        raise RuntimeError(
            "GENERATION_BACKEND=claude but ANTHROPIC_API_KEY is not set. "
            "Add it to backend/.env or docker-compose.yml."
        )
    return anthropic.Anthropic(api_key=settings.anthropic_api_key)


def generate_claude(question: str, contexts: list[str]) -> str:
    client = get_claude_client()
    context_block = "\n\n".join(f"[{i+1}] {c}" for i, c in enumerate(contexts))
    system = (
        "You are a helpful assistant answering questions using only the "
        "provided context. If the answer isn't in the context, say you "
        "don't know rather than guessing. Cite sources like [1], [2] where "
        "relevant."
    )
    message = client.messages.create(
        model=settings.claude_model,
        max_tokens=512,
        system=system,
        messages=[
            {
                "role": "user",
                "content": f"Context:\n{context_block}\n\nQuestion: {question}",
            }
        ],
    )
    return "".join(block.text for block in message.content if block.type == "text").strip()


def build_prompt(question: str, contexts: list[str]) -> str:
    """Used only for the local flan-t5 backend; Claude gets context/question separately."""
    context_block = "\n\n".join(f"[{i+1}] {c}" for i, c in enumerate(contexts))
    return (
        "Answer the question using ONLY the context below. "
        "If the answer isn't in the context, say you don't know.\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )


def retrieve(question: str, top_k: int) -> list[dict[str, Any]]:
    query_vec = embed_query(question)
    return supabase_service.retrieve(query_vec, top_k)


def answer_question(question: str, top_k: int | None = None) -> dict[str, Any]:
    k = top_k or settings.top_k
    results = retrieve(question, k)

    if not results:
        return {
            "answer": "No relevant documents found, or no documents have been uploaded yet.",
            "sources": [],
        }

    contexts = [row["text"] for row in results]

    if settings.generation_backend == "claude":
        output = generate_claude(question, contexts)
    else:
        output = generate_local(build_prompt(question, contexts))

    sources = [
        {
            "document_id": row["document_id"],
            "filename": row.get("filename") or "unknown",
            "chunk_index": row.get("chunk_index", 0),
            "text": row["text"],
            "score": float(row.get("similarity", 0.0)),
        }
        for row in results
    ]

    return {"answer": output, "sources": sources}
