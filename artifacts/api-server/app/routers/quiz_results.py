"""Quiz results routes."""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth import get_current_user_id
from app.database import execute, execute_one
from app.routers.users import _get_or_create_user

router = APIRouter(prefix="/quiz-results", tags=["quiz-results"])


def _serialize_result(r: dict) -> dict:
    answers = r.get("answers", [])
    if isinstance(answers, str):
        answers = json.loads(answers)
    weak = r.get("weak_concepts", [])
    if isinstance(weak, str):
        weak = json.loads(weak)
    return {
        "id": r["id"],
        "quizId": r["quiz_id"],
        "quizTitle": r.get("quiz_title", ""),
        "subjectName": r.get("subject_name", ""),
        "score": float(r["score"]),
        "totalQuestions": r["total_questions"],
        "correctAnswers": r["correct_answers"],
        "timeTaken": r.get("time_taken"),
        "answers": answers,
        "weakConcepts": weak,
        "aiAnalysis": r.get("ai_analysis"),
        "completedAt": str(r["completed_at"]),
    }


@router.get("")
async def list_quiz_results(
    subjectId: Optional[int] = Query(None),
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    query = """
        SELECT qr.*, q.title as quiz_title, s.name as subject_name
        FROM quiz_results qr
        JOIN quizzes q ON q.id = qr.quiz_id
        JOIN subjects s ON s.id = q.subject_id
        WHERE qr.student_id = %s
    """
    params = [user["id"]]
    if subjectId:
        query += " AND q.subject_id = %s"
        params.append(subjectId)
    query += " ORDER BY qr.completed_at DESC"
    rows = execute(query, params)
    return [_serialize_result(r) for r in rows]


@router.get("/{result_id}")
async def get_quiz_result(
    result_id: int,
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    row = execute_one(
        """SELECT qr.*, q.title as quiz_title, s.name as subject_name
           FROM quiz_results qr
           JOIN quizzes q ON q.id = qr.quiz_id
           JOIN subjects s ON s.id = q.subject_id
           WHERE qr.id = %s AND qr.student_id = %s""",
        (result_id, user["id"]),
    )
    if not row:
        raise HTTPException(status_code=404, detail="Result not found")
    return _serialize_result(row)
