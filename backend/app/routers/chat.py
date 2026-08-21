"""Chat Router for conversational economic research, agent execution, and session history."""
import logging
from fastapi import APIRouter, Depends, HTTPException
from app.services.auth_service import get_optional_user
from app.agents.claude_agent import run_claude_agent
from app.supabase_client import get_supabase
from app.schemas.auth import CurrentUser
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ChatSessionOut,
    ChatMessageOut,
    SourceCitation,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def send_chat_message(
    payload: ChatRequest,
    user: CurrentUser | None = Depends(get_optional_user),
):
    """
    Executes the autonomous Claude Research Agent on the user question,
    stores the conversation turn in Supabase, and returns the grounded answer + citations + charts.
    """
    client = get_supabase()
    session_id = payload.session_id
    user_id = user.id if user else None

    conversation_history = []

    # 1. Resolve or create chat session
    if session_id:
        # Load recent message history for context
        hist_res = (
            client.table("chat_messages")
            .select("role, content")
            .eq("session_id", session_id)
            .order("created_at", desc=False)
            .limit(6)
            .execute()
        )
        if hist_res.data:
            conversation_history = hist_res.data
    elif user_id:
        # Create a new session with initial title based on question
        title_snippet = payload.question[:40].strip() + ("..." if len(payload.question) > 40 else "")
        sess_res = client.table("chat_sessions").insert({
            "user_id": user_id,
            "title": title_snippet,
        }).execute()
        if sess_res.data:
            session_id = sess_res.data[0]["id"]
    else:
        session_id = "guest-session"

    # 2. Run Claude Agent with tool calling & token constraints
    agent_result = run_claude_agent(
        question=payload.question,
        conversation_history=conversation_history,
        filter_years=payload.years,
    )

    answer = agent_result["answer"]
    sources_data = agent_result.get("sources", [])
    chart_data = agent_result.get("chart_data")

    # 3. Persist messages if inside a valid database session
    if session_id and session_id != "guest-session":
        try:
            # User message
            client.table("chat_messages").insert({
                "session_id": session_id,
                "role": "user",
                "content": payload.question,
            }).execute()

            # Assistant message
            client.table("chat_messages").insert({
                "session_id": session_id,
                "role": "assistant",
                "content": answer,
                "sources": sources_data,
                "chart_data": chart_data,
            }).execute()
        except Exception as e:
            logger.warning(f"Could not persist chat messages: {e}")

    # Build validated citation objects
    citations = [
        SourceCitation(
            survey_id=s.get("survey_id", 0),
            year=str(s.get("year", "")),
            page_number=int(s.get("page_number", 0)),
            chapter_title=s.get("chapter_title"),
            section_title=s.get("section_title"),
            chunk_index=int(s.get("chunk_index", 0)),
            text=s.get("text", ""),
            score=float(s.get("score", 0.0)),
        )
        for s in sources_data
    ]

    return ChatResponse(
        answer=answer,
        sources=citations,
        chart_data=chart_data,
        session_id=session_id or "",
    )


@router.get("/sessions", response_model=list[ChatSessionOut])
def get_user_sessions(user: CurrentUser | None = Depends(get_optional_user)):
    """Lists recent research chat sessions for the authenticated user."""
    if not user:
        return []
    client = get_supabase()
    res = (
        client.table("chat_sessions")
        .select("*")
        .eq("user_id", user.id)
        .order("updated_at", desc=True)
        .limit(20)
        .execute()
    )
    return res.data or []


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageOut])
def get_session_messages(
    session_id: str,
    user: CurrentUser | None = Depends(get_optional_user),
):
    """Retrieves full conversation messages and citations for a specific chat session."""
    client = get_supabase()
    res = (
        client.table("chat_messages")
        .select("*")
        .eq("session_id", session_id)
        .order("created_at", desc=False)
        .execute()
    )
    return res.data or []


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: str,
    user: CurrentUser | None = Depends(get_optional_user),
):
    """Deletes a chat session and its conversation history."""
    if not user:
        raise HTTPException(401, "Authentication required.")
    client = get_supabase()
    client.table("chat_sessions").delete().eq("id", session_id).eq("user_id", user.id).execute()
    return {"deleted": session_id}
