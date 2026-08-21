from fastapi import APIRouter
from app.schemas import ChatRequest, ChatResponse
from app.rag_service import answer_question

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest):
    return answer_question(payload.question, payload.top_k)
