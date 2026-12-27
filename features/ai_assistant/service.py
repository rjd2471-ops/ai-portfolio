import logging
import time
import uuid

from fastapi import HTTPException
from google import genai
from google.genai import types

from core.config import get_settings
from features.ai_assistant.prompts import SYSTEM_PROMPT, build_user_prompt
from features.ai_assistant.retriever import retrieve_portfolio_context

settings = get_settings()
client = genai.Client(api_key=settings.GEMINI_API_KEY)
logger = logging.getLogger("uvicorn.error")

# Portfolio data is reused for this long before reloading.
CACHE_SECONDS = 300
_cache = {"time": 0.0, "data": None}


# Load portfolio information, using the cache when it is fresh.
def get_context(pool):
    expired = time.monotonic() - _cache["time"] > CACHE_SECONDS

    if _cache["data"] is None or expired:
        # The database connection is released as soon as loading ends.
        with pool.connection() as connection:
            _cache["data"] = retrieve_portfolio_context(connection)
        _cache["time"] = time.monotonic()

    return _cache["data"]


# Ask Gemini to answer using the portfolio information.
def generate_answer(question: str, context: str) -> str:
    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=build_user_prompt(question=question, context=context),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
        ),
    )

    answer = (response.text or "").strip()

    if not answer:
        raise RuntimeError("Gemini returned an empty response.")

    return answer


# Process a visitor's chat request.
def process_chat(pool, question: str, session_id: str | None = None):
    start = time.perf_counter()
    data = get_context(pool)
    loaded = time.perf_counter()

    try:
        answer = generate_answer(question, data["context"])
    except Exception:
        logger.exception("Gemini request failed")
        raise HTTPException(status_code=503, detail="Assistant unavailable.")

    logger.info(
        "chat: data %.2fs, gemini %.2fs",
        loaded - start,
        time.perf_counter() - loaded,
    )

    return {
        "answer": answer,
        "sources": data["sources"],
        "session_id": session_id or str(uuid.uuid4()),
    }