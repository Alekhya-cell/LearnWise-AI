"""Progress tracking routes."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from app.auth import get_current_user_id
from app.database import execute, execute_one
from app.routers.users import _get_or_create_user

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("")
async def get_progress(
    subjectId: Optional[int] = Query(None),
    days: Optional[int] = Query(30),
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    days = days or 30

    query = """
        SELECT
            DATE(qr.completed_at) as date,
            AVG(qr.score) as score,
            COUNT(*) as quiz_count,
            q.subject_id,
            s.name as subject_name
        FROM quiz_results qr
        JOIN quizzes q ON q.id = qr.quiz_id
        JOIN subjects s ON s.id = q.subject_id
        WHERE qr.student_id = %s
          AND qr.completed_at >= NOW() - INTERVAL '%s days'
    """
    params = [user["id"], days]
    if subjectId:
        query += " AND q.subject_id = %s"
        params.append(subjectId)
    query += " GROUP BY DATE(qr.completed_at), q.subject_id, s.name ORDER BY date"

    rows = execute(query, params)

    entries = [{
        "date": str(r["date"]),
        "score": float(r["score"]),
        "quizCount": r["quiz_count"],
        "subjectId": r.get("subject_id"),
        "subjectName": r.get("subject_name"),
    } for r in rows]

    # Calculate stats
    all_results = execute(
        """SELECT score FROM quiz_results WHERE student_id = %s""",
        (user["id"],),
    )
    avg_score = sum(float(r["score"]) for r in all_results) / len(all_results) if all_results else 0.0

    # Calculate improvement (compare first half vs second half of entries)
    improvement = 0.0
    if len(entries) >= 4:
        mid = len(entries) // 2
        first_avg = sum(e["score"] for e in entries[:mid]) / mid
        second_avg = sum(e["score"] for e in entries[mid:]) / (len(entries) - mid)
        improvement = second_avg - first_avg

    # Calculate streak
    from datetime import date, timedelta
    streak = 0
    today = date.today()
    result_dates = set()
    for r in execute(
        "SELECT DISTINCT DATE(completed_at) as d FROM quiz_results WHERE student_id = %s",
        (user["id"],),
    ):
        result_dates.add(str(r["d"]))

    check_date = today
    while str(check_date) in result_dates:
        streak += 1
        check_date -= timedelta(days=1)

    return {
        "entries": entries,
        "averageScore": round(avg_score, 1),
        "totalQuizzes": len(all_results),
        "improvement": round(improvement, 1),
        "streak": streak,
    }
