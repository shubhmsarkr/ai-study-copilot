import logging

from fastapi import APIRouter, HTTPException
from google.genai import _interactions_errors, errors

from app.schemas import ChatRequest, ChatResponse
from app.services.gemini import generate_reply

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
def send_message(payload: ChatRequest):
    try:
        reply, interaction_id = generate_reply(
            message=payload.message,
            previous_interaction_id=payload.previous_interaction_id,
        )
        return ChatResponse(reply=reply, interaction_id=interaction_id)
    except _interactions_errors.RateLimitError as exc:
        raise HTTPException(
            status_code=429,
            detail="Gemini rate limit reached—wait a moment and try again.",
        ) from exc
    except _interactions_errors.APITimeoutError as exc:
        raise HTTPException(
            status_code=504,
            detail="Gemini took too long to respond. Please try again.",
        ) from exc
    except _interactions_errors.APIConnectionError as exc:
        raise HTTPException(
            status_code=502,
            detail="Could not reach Gemini. Check your connection and try again.",
        ) from exc
    except _interactions_errors.APIStatusError as exc:
        logger.exception("Gemini Interactions API error")
        raw_code = exc.status_code
        status = raw_code if raw_code in (400, 401, 403, 404, 429, 503) else 502
        raise HTTPException(
            status_code=status,
            detail=f"AI service error ({status}).",
        ) from exc
    except errors.APIError as exc:
        logger.exception("Gemini API error")
        status = exc.code if exc.code in (400, 401, 403, 404, 429, 503) else 502
        raise HTTPException(
            status_code=status,
            detail=f"AI service error ({status}).",
        ) from exc