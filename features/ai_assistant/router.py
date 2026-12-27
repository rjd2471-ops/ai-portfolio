from fastapi import APIRouter, Request,HTTPException,Depends
import time
from features.ai_assistant.schemas import ChatRequest, ChatResponse
from features.ai_assistant.service import process_chat


# Create the AI assistant router.
router = APIRouter()

hits: dict[str, list[float]] = {}


def limit_chat(request: Request):
    ip = request.client.host
    now = time.time()
    recent = [t for t in hits.get(ip, []) if now - t < 60]
    if len(recent) >= 5:
        raise HTTPException(429, "Too many questions. Try again in a minute.")
    hits[ip] = recent + [now]

# Handle visitor chat requests.
@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(limit_chat)])
def chat(body: ChatRequest, request: Request):
    return process_chat(
        pool=request.app.state.db_pool,
        question=body.question,
        session_id=body.session_id,
    )


