"""AI chatbot tutor routes."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth import get_current_user_id
from app.database import execute, execute_one
from app.routers.users import _get_or_create_user

router = APIRouter(prefix="/chat", tags=["chat"])


def _serialize_msg(m: dict) -> dict:
    return {
        "id": m["id"],
        "role": m["role"],
        "content": m["content"],
        "subjectContext": m.get("subject_context"),
        "createdAt": str(m["created_at"]),
    }


@router.get("/messages")
async def get_chat_history(
    limit: Optional[int] = Query(50),
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    rows = execute(
        """SELECT * FROM chat_logs WHERE user_id = %s
           ORDER BY created_at DESC LIMIT %s""",
        (user["id"], limit or 50),
    )
    # Return in chronological order
    return [_serialize_msg(r) for r in reversed(rows)]


@router.post("/messages", status_code=201)
async def send_chat_message(
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    """Send message to AI tutor and get a response."""
    from app.services.ai_service import get_chat_response
    from app.routers.learning_gaps import _get_user_gap_concepts

    user = _get_or_create_user(clerk_id)
    user_message = body.get("message", "").strip()
    subject_context = body.get("subjectContext")

    if not user_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # Save user message
    execute_one(
        """INSERT INTO chat_logs (user_id, role, content, subject_context)
           VALUES (%s, 'user', %s, %s) RETURNING *""",
        (user["id"], user_message, subject_context),
    )

    # Get recent chat history for context
    history = execute(
        """SELECT role, content FROM chat_logs
           WHERE user_id = %s ORDER BY created_at DESC LIMIT 20""",
        (user["id"],),
    )
    history = list(reversed(history))

    # Get student's weak concepts for context
    student_gaps = _get_user_gap_concepts(user["id"])

    # Get AI response
    ai_reply = get_chat_response(
        user_message=user_message,
        chat_history=history[:-1],  # Exclude the just-saved message
        subject_context=subject_context,
        student_gaps=student_gaps,
    )

    # Save AI response
    saved = execute_one(
        """INSERT INTO chat_logs (user_id, role, content, subject_context)
           VALUES (%s, 'assistant', %s, %s) RETURNING *""",
        (user["id"], ai_reply, subject_context),
    )

    return _serialize_msg(saved)
