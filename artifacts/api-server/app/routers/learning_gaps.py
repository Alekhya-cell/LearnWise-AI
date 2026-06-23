"""Learning gap detection routes."""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth import get_current_user_id
from app.database import execute, execute_one
from app.routers.users import _get_or_create_user

router = APIRouter(prefix="/learning-gaps", tags=["learning-gaps"])


def _serialize_gap(g: dict) -> dict:
    recs = g.get("recommendations", [])
    if isinstance(recs, str):
        recs = json.loads(recs)
    return {
        "id": g["id"],
        "subjectId": g["subject_id"],
        "subjectName": g.get("subject_name", ""),
        "concept": g["concept"],
        "severity": g["severity"],
        "description": g.get("description"),
        "recommendations": recs,
        "occurrences": g.get("occurrences", 1),
        "resolved": bool(g.get("resolved", False)),
        "detectedAt": str(g["detected_at"]),
    }


def _get_user_gap_concepts(user_id: int, subject_id: Optional[int] = None) -> list[str]:
    """Get list of gap concept names for a user."""
    query = "SELECT concept FROM learning_gaps WHERE student_id = %s AND resolved = FALSE"
    params = [user_id]
    if subject_id:
        query += " AND subject_id = %s"
        params.append(subject_id)
    rows = execute(query, params)
    return [r["concept"] for r in rows]


def _upsert_learning_gap(
    student_id: int,
    subject_id: int,
    concept: str,
    severity: str,
):
    """Insert or update a learning gap record."""
    recs = json.dumps([
        f"Review {concept} fundamentals",
        f"Practice more {concept} problems",
        f"Ask your teacher about {concept}",
    ])
    execute(
        """INSERT INTO learning_gaps (student_id, subject_id, concept, severity, recommendations, occurrences)
           VALUES (%s, %s, %s, %s, %s, 1)
           ON CONFLICT (student_id, concept, subject_id)
           DO UPDATE SET
             occurrences = learning_gaps.occurrences + 1,
             severity = EXCLUDED.severity,
             resolved = FALSE,
             detected_at = NOW()""",
        (student_id, subject_id, concept, severity, recs),
    )


@router.get("")
async def list_learning_gaps(
    subjectId: Optional[int] = Query(None),
    resolved: Optional[bool] = Query(None),
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    query = """
        SELECT lg.*, s.name as subject_name
        FROM learning_gaps lg
        JOIN subjects s ON s.id = lg.subject_id
        WHERE lg.student_id = %s
    """
    params = [user["id"]]
    if subjectId:
        query += " AND lg.subject_id = %s"
        params.append(subjectId)
    if resolved is not None:
        query += " AND lg.resolved = %s"
        params.append(resolved)
    query += " ORDER BY lg.severity DESC, lg.occurrences DESC"
    rows = execute(query, params)
    return [_serialize_gap(r) for r in rows]


@router.post("/analyze")
async def analyze_learning_gaps(clerk_id: str = Depends(get_current_user_id)):
    """Trigger AI analysis to detect and update learning gaps."""
    from app.services.ai_service import generate_gap_report

    user = _get_or_create_user(clerk_id)

    # Get all gaps
    gaps = execute(
        """SELECT lg.*, s.name as subject_name
           FROM learning_gaps lg
           JOIN subjects s ON s.id = lg.subject_id
           WHERE lg.student_id = %s AND lg.resolved = FALSE
           ORDER BY lg.severity DESC""",
        (user["id"],),
    )

    new_gaps_count = 0
    # Re-analyze recent quiz results to find new gaps
    recent_results = execute(
        """SELECT qr.*, q.title as quiz_title, s.name as subject_name, q.subject_id
           FROM quiz_results qr
           JOIN quizzes q ON q.id = qr.quiz_id
           JOIN subjects s ON s.id = q.subject_id
           WHERE qr.student_id = %s AND qr.completed_at > NOW() - INTERVAL '7 days'
           ORDER BY qr.completed_at DESC""",
        (user["id"],),
    )

    for result in recent_results:
        weak = result.get("weak_concepts", [])
        if isinstance(weak, str):
            weak = json.loads(weak)
        for concept in weak:
            severity = "high" if float(result["score"]) < 40 else "medium" if float(result["score"]) < 70 else "low"
            _upsert_learning_gap(user["id"], result["subject_id"], concept, severity)
            new_gaps_count += 1

    # Get updated gaps
    updated_gaps = execute(
        """SELECT lg.*, s.name as subject_name
           FROM learning_gaps lg
           JOIN subjects s ON s.id = lg.subject_id
           WHERE lg.student_id = %s
           ORDER BY lg.severity DESC""",
        (user["id"],),
    )

    name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip() or "Student"
    gaps_data = [{"concept": g["concept"], "subject": g.get("subject_name"), "severity": g["severity"]}
                 for g in updated_gaps[:10]]
    summary = generate_gap_report(name, gaps_data) if gaps_data else "No learning gaps detected. Keep up the great work!"

    return {
        "totalGaps": len(updated_gaps),
        "newGaps": new_gaps_count,
        "resolvedGaps": 0,
        "gaps": [_serialize_gap(g) for g in updated_gaps],
        "summary": summary,
    }


@router.post("/{gap_id}/resolve")
async def resolve_learning_gap(
    gap_id: int,
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    gap = execute_one(
        """UPDATE learning_gaps SET resolved = TRUE, resolved_at = NOW()
           WHERE id = %s AND student_id = %s RETURNING *""",
        (gap_id, user["id"]),
    )
    if not gap:
        raise HTTPException(status_code=404, detail="Gap not found")
    subject = execute_one("SELECT name FROM subjects WHERE id = %s", (gap["subject_id"],))
    gap["subject_name"] = subject["name"] if subject else ""
    return _serialize_gap(gap)
