"""Flashcard routes — auto-generated from learning gaps using AI."""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth import get_current_user_id
from app.database import execute, execute_one
from app.routers.users import _get_or_create_user

router = APIRouter(prefix="/flashcards", tags=["flashcards"])


def _serialize_card(c: dict) -> dict:
    return {
        "id": c["id"],
        "deckId": c["deck_id"],
        "front": c["front"],
        "back": c["back"],
        "concept": c.get("concept"),
        "difficulty": c.get("difficulty", "medium"),
        "lastReviewed": str(c["last_reviewed"]) if c.get("last_reviewed") else None,
        "nextReview": str(c["next_review"]) if c.get("next_review") else None,
        "easeFactor": float(c.get("ease_factor", 2.5)),
        "interval": c.get("interval", 1),
        "repetitions": c.get("repetitions", 0),
    }


def _serialize_deck(d: dict) -> dict:
    return {
        "id": d["id"],
        "name": d["name"],
        "description": d.get("description"),
        "subjectId": d["subject_id"],
        "subjectName": d.get("subject_name", ""),
        "cardCount": d.get("card_count", 0),
        "dueCount": d.get("due_count", 0),
        "isAiGenerated": bool(d.get("is_ai_generated", False)),
        "createdAt": str(d["created_at"]),
    }


@router.get("/decks")
async def list_decks(clerk_id: str = Depends(get_current_user_id)):
    user = _get_or_create_user(clerk_id)
    rows = execute(
        """SELECT fd.*, s.name as subject_name,
                  COUNT(fc.id) as card_count,
                  COUNT(CASE WHEN fc.next_review <= NOW() OR fc.next_review IS NULL THEN 1 END) as due_count
           FROM flashcard_decks fd
           JOIN subjects s ON s.id = fd.subject_id
           LEFT JOIN flashcards fc ON fc.deck_id = fd.id
           WHERE fd.student_id = %s
           GROUP BY fd.id, s.name
           ORDER BY fd.created_at DESC""",
        (user["id"],),
    )
    return [_serialize_deck(r) for r in rows]


@router.post("/decks/generate", status_code=201)
async def generate_deck_from_gaps(
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    """Generate a flashcard deck from the student's learning gaps using AI."""
    from app.services.ai_service import generate_flashcards

    user = _get_or_create_user(clerk_id)
    subject_id = body.get("subjectId")
    gap_concepts = body.get("concepts", [])
    card_count = min(body.get("cardCount", 15), 30)

    # Get subject
    subject = execute_one("SELECT * FROM subjects WHERE id = %s", (subject_id,))
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    # If no concepts specified, pull from gaps
    if not gap_concepts:
        gaps = execute(
            "SELECT concept FROM learning_gaps WHERE student_id = %s AND subject_id = %s AND resolved = FALSE ORDER BY occurrences DESC LIMIT 8",
            (user["id"], subject_id),
        )
        gap_concepts = [g["concept"] for g in gaps]

    if not gap_concepts:
        raise HTTPException(status_code=400, detail="No learning gaps found for this subject. Take a quiz first!")

    # Generate cards via AI
    try:
        cards_data = generate_flashcards(
            subject=subject["name"],
            concepts=gap_concepts,
            count=card_count,
        )
    except RuntimeError as e:
        err = str(e)
        if "insufficient_quota" in err or "429" in err:
            raise HTTPException(
                status_code=402,
                detail="OpenAI API quota exceeded. Please top up your OpenAI account at platform.openai.com/account/billing.",
            )
        raise HTTPException(status_code=500, detail=f"AI generation failed: {err}")

    # Create deck
    deck_name = body.get("name") or f"{subject['name']} — Gap Review"
    deck = execute_one(
        """INSERT INTO flashcard_decks (student_id, subject_id, name, description, is_ai_generated)
           VALUES (%s, %s, %s, %s, TRUE) RETURNING *""",
        (user["id"], subject_id, deck_name,
         f"Auto-generated from learning gaps: {', '.join(gap_concepts[:3])}" + ("..." if len(gap_concepts) > 3 else "")),
    )

    # Insert cards
    for card in cards_data:
        execute_one(
            """INSERT INTO flashcards (deck_id, front, back, concept, difficulty)
               VALUES (%s, %s, %s, %s, %s)""",
            (deck["id"], card["front"], card["back"], card.get("concept"), card.get("difficulty", "medium")),
        )

    deck["subject_name"] = subject["name"]
    deck["card_count"] = len(cards_data)
    deck["due_count"] = len(cards_data)
    return _serialize_deck(deck)


@router.post("/decks", status_code=201)
async def create_deck(body: dict, clerk_id: str = Depends(get_current_user_id)):
    user = _get_or_create_user(clerk_id)
    subject = execute_one("SELECT * FROM subjects WHERE id = %s", (body["subjectId"],))
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    deck = execute_one(
        """INSERT INTO flashcard_decks (student_id, subject_id, name, description)
           VALUES (%s, %s, %s, %s) RETURNING *""",
        (user["id"], body["subjectId"], body["name"], body.get("description")),
    )
    deck["subject_name"] = subject["name"]
    deck["card_count"] = 0
    deck["due_count"] = 0
    return _serialize_deck(deck)


@router.get("/decks/{deck_id}/cards")
async def list_cards(deck_id: int, clerk_id: str = Depends(get_current_user_id)):
    user = _get_or_create_user(clerk_id)
    deck = execute_one("SELECT * FROM flashcard_decks WHERE id = %s AND student_id = %s", (deck_id, user["id"]))
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    cards = execute("SELECT * FROM flashcards WHERE deck_id = %s ORDER BY id", (deck_id,))
    return [_serialize_card(c) for c in cards]


@router.get("/decks/{deck_id}/study")
async def get_due_cards(deck_id: int, clerk_id: str = Depends(get_current_user_id)):
    """Get cards due for review (next_review <= now or never reviewed)."""
    user = _get_or_create_user(clerk_id)
    deck = execute_one("SELECT * FROM flashcard_decks WHERE id = %s AND student_id = %s", (deck_id, user["id"]))
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    cards = execute(
        """SELECT * FROM flashcards
           WHERE deck_id = %s AND (next_review IS NULL OR next_review <= NOW())
           ORDER BY RANDOM() LIMIT 20""",
        (deck_id,),
    )
    return [_serialize_card(c) for c in cards]


@router.post("/cards/{card_id}/review")
async def review_card(card_id: int, body: dict, clerk_id: str = Depends(get_current_user_id)):
    """
    Submit a review for a card using SM-2 algorithm.
    quality: 0-5 (0=complete blackout, 5=perfect recall)
    """
    user = _get_or_create_user(clerk_id)
    card = execute_one(
        """SELECT fc.* FROM flashcards fc
           JOIN flashcard_decks fd ON fd.id = fc.deck_id
           WHERE fc.id = %s AND fd.student_id = %s""",
        (card_id, user["id"]),
    )
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    quality = max(0, min(5, int(body.get("quality", 3))))

    # SM-2 spaced repetition algorithm
    ef = float(card.get("ease_factor", 2.5))
    reps = int(card.get("repetitions", 0))
    interval = int(card.get("interval", 1))

    if quality >= 3:
        if reps == 0:
            interval = 1
        elif reps == 1:
            interval = 6
        else:
            interval = round(interval * ef)
        reps += 1
    else:
        reps = 0
        interval = 1

    ef = max(1.3, ef + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))

    updated = execute_one(
        """UPDATE flashcards
           SET ease_factor = %s, interval = %s, repetitions = %s,
               last_reviewed = NOW(),
               next_review = NOW() + INTERVAL '1 day' * %s
           WHERE id = %s RETURNING *""",
        (ef, interval, reps, interval, card_id),
    )
    return _serialize_card(updated)


@router.delete("/decks/{deck_id}", status_code=204)
async def delete_deck(deck_id: int, clerk_id: str = Depends(get_current_user_id)):
    user = _get_or_create_user(clerk_id)
    execute("DELETE FROM flashcard_decks WHERE id = %s AND student_id = %s", (deck_id, user["id"]))
