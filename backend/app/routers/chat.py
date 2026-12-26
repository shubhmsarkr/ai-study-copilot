import logging

from fastapi import APIRouter, Depends, HTTPException
from google.genai import _interactions_errors, errors
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Conversation, Message, utc_now
from app.schemas import ChatRequest, ChatResponse
from app.services.gemini import generate_reply

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])


def make_title(text: str) -> str:
    cleaned = " ".join(text.split())
    if not cleaned:
        return "New Chat"
    return cleaned[:57] + "..." if len(cleaned) > 60 else cleaned


@router.post("", response_model=ChatResponse)
def send_message(payload: ChatRequest, db: Session = Depends(get_db)):
    conversation = None
    prev_interaction_id = payload.previous_interaction_id
    is_empty_existing_thread = False

    if payload.conversation_id is not None:
        conversation = db.get(Conversation, payload.conversation_id)
        if conversation is None:
            raise HTTPException(status_code=404, detail="Conversation not found.")

        has_messages = (
            db.scalar(
                select(Message.id)
                .where(Message.conversation_id == conversation.id)
                .limit(1)
            )
            is not None
        )
        is_empty_existing_thread = not has_messages

        if prev_interaction_id is None and has_messages:
            prev_interaction_id = db.scalar(
                select(Message.interaction_id)
                .where(
                    Message.conversation_id == conversation.id,
                    Message.role == "assistant",
                    Message.interaction_id.is_not(None),
                )
                .order_by(Message.id.desc())
                .limit(1)
            )

    try:
        reply, interaction_id = generate_reply(
            message=payload.message,
            previous_interaction_id=prev_interaction_id,
        )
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
        status_code = (
            exc.status_code if exc.status_code in (400, 401, 403, 404, 429, 503) else 502
        )
        raise HTTPException(
            status_code=status_code,
            detail=f"AI service error ({status_code}).",
        ) from exc
    except errors.APIError as exc:
        logger.exception("Gemini API error")
        status_code = (
            exc.code if exc.code in (400, 401, 403, 404, 429, 503) else 502
        )
        raise HTTPException(
            status_code=status_code,
            detail=f"AI service error ({status_code}).",
        ) from exc

    if conversation is None:
        conversation = Conversation(title=make_title(payload.message))
        db.add(conversation)
        db.flush()  # generates conversation.id before inserting messages
    else:
        if is_empty_existing_thread and conversation.title == "New Chat":
            conversation.title = make_title(payload.message)
        conversation.updated_at = utc_now()

    user_msg = Message(
        conversation_id=conversation.id,
        role="user",
        content=payload.message,
    )
    assistant_msg = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=reply,
        interaction_id=interaction_id,
    )
    db.add_all([user_msg, assistant_msg])
    db.commit()

    return ChatResponse(
        reply=reply,
        interaction_id=interaction_id,
        conversation_id=conversation.id,
    )