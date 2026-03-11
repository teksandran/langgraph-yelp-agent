from fastapi import APIRouter, HTTPException
from app.models import ChatRequest, ChatResponse
from app.graph.agent import run_chat

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(payload: ChatRequest):
    try:
        result = await run_chat(
            user_message=payload.message,
            thread_id=payload.thread_id,
        )
        return ChatResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc