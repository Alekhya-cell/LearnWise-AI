"""Teacher-specific routes."""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth import get_current_user_id
from app.database import execute, execute_one

router = APIRouter(prefix="/teacher", tags=["teacher"])


def _ser_student(s: dict) -> dict:
    return {
        "id": s["id"], "email": s["email"],
        "firstName": s.get("first_name"), "lastName": s.get("last_name"),
        "grade": s.get("grade"),
        "averageScore": round(float(s.get("avg_score", 0) or 0), 1),
        "totalQuizzes": s.get("total_quizzes", 0) or 0,
        "activeGaps": s.get("active_gaps", 0) or 0,
        "lastActive": str(s["last_active"]) if s.get("last_active") else None,
    }


@router.get("/students")
async def list_students(clerk_id: str = Depends(get_current_user_id)):
    rows = execute(
        """SELECT u.id, u.email, u.first_name, u.last_name, u.grade,
                  COALESCE(AVG(qr.score), 0) as avg_score,
                  COUNT(DISTINCT qr.id) as total_quizzes,
                  COUNT(DISTINCT lg.id) as active_gaps,
                  MAX(qr.completed_at) as last_active
           FROM users u
           LEFT JOIN quiz_results qr ON qr.student_id = u.id
           LEFT JOIN learning_gaps lg ON lg.student_id = u.id AND lg.resolved = FALSE
           WHERE u.role = 'student'
           GROUP BY u.id ORDER BY u.created_at DESC""",
    )
    return [_ser_student(r) for r in rows]


@router.get("/students/{student_id}")
async def get_student_detail(
    student_id: int,
    clerk_id: str = Depends(get_current_user_id),
):
    student = execute_one("SELECT * FROM users WHERE id = %s AND role = 'student'", (student_id,))
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    stats = execute_one(
        "SELECT COALESCE(AVG(score), 0) as avg, COUNT(*) as total FROM quiz_results WHERE student_id = %s",
        (student_id,),
    )

    recent = execute(
        """SELECT qr.*, q.title as quiz_title, s.name as subject_name
           FROM quiz_results qr
           JOIN quizzes q ON q.id = qr.quiz_id
           JOIN subjects s ON s.id = q.subject_id
           WHERE qr.student_id = %s ORDER BY qr.completed_at DESC LIMIT 10""",
        (student_id,),
    )

    def _ser_result(r):
        answers = r.get("answers", [])
        if isinstance(answers, str):
            answers = json.loads(answers)
        weak = r.get("weak_concepts", [])
        if isinstance(weak, str):
            weak = json.loads(weak)
        return {
            "id": r["id"], "quizId": r["quiz_id"], "quizTitle": r["quiz_title"],
            "subjectName": r["subject_name"], "score": float(r["score"]),
            "totalQuestions": r["total_questions"], "correctAnswers": r["correct_answers"],
            "timeTaken": r.get("time_taken"), "answers": answers, "weakConcepts": weak,
            "aiAnalysis": r.get("ai_analysis"), "completedAt": str(r["completed_at"]),
        }

    gaps = execute(
        """SELECT lg.*, s.name as subject_name FROM learning_gaps lg
           JOIN subjects s ON s.id = lg.subject_id
           WHERE lg.student_id = %s ORDER BY lg.severity DESC""",
        (student_id,),
    )

    def _ser_gap(g):
        recs = g.get("recommendations", [])
        if isinstance(recs, str):
            recs = json.loads(recs)
        return {
            "id": g["id"], "subjectId": g["subject_id"], "subjectName": g.get("subject_name", ""),
            "concept": g["concept"], "severity": g["severity"], "description": g.get("description"),
            "recommendations": recs, "occurrences": g.get("occurrences", 1),
            "resolved": bool(g.get("resolved", False)), "detectedAt": str(g["detected_at"]),
        }

    progress = execute(
        """SELECT DATE(completed_at) as date, AVG(score) as score, COUNT(*) as quiz_count
           FROM quiz_results WHERE student_id = %s
           GROUP BY DATE(completed_at) ORDER BY date""",
        (student_id,),
    )

    return {
        "id": student["id"], "email": student["email"],
        "firstName": student.get("first_name"), "lastName": student.get("last_name"),
        "grade": student.get("grade"), "school": student.get("school"),
        "averageScore": round(float(stats["avg"]), 1),
        "totalQuizzes": stats["total"],
        "recentResults": [_ser_result(r) for r in recent],
        "learningGaps": [_ser_gap(g) for g in gaps],
        "progress": [{"date": str(r["date"]), "score": float(r["score"]), "quizCount": r["quiz_count"]} for r in progress],
    }


@router.get("/analytics")
async def get_class_analytics(
    subjectId: Optional[int] = Query(None),
    clerk_id: str = Depends(get_current_user_id),
):
    params_base = []
    subject_filter = ""
    if subjectId:
        subject_filter = " AND q.subject_id = %s"
        params_base.append(subjectId)

    total = execute_one("SELECT COUNT(*) as c FROM users WHERE role = 'student'", ())
    avg = execute_one(
        f"SELECT COALESCE(AVG(qr.score), 0) as avg FROM quiz_results qr JOIN quizzes q ON q.id = qr.quiz_id WHERE 1=1{subject_filter}",
        params_base or None,
    )

    # Score distribution
    distribution = execute(
        f"""SELECT
              CASE
                WHEN score >= 90 THEN '90-100'
                WHEN score >= 80 THEN '80-89'
                WHEN score >= 70 THEN '70-79'
                WHEN score >= 60 THEN '60-69'
                ELSE 'Below 60'
              END as range,
              COUNT(*) as count
           FROM quiz_results qr JOIN quizzes q ON q.id = qr.quiz_id
           WHERE 1=1{subject_filter}
           GROUP BY range ORDER BY range DESC""",
        params_base or None,
    )

    # Common gaps
    common_gaps = execute(
        """SELECT concept, COUNT(DISTINCT student_id) as student_count,
                  MAX(severity) as severity
           FROM learning_gaps WHERE resolved = FALSE
           GROUP BY concept ORDER BY student_count DESC LIMIT 10""",
    )

    # Weekly trend
    weekly = execute(
        f"""SELECT DATE(qr.completed_at) as date, AVG(qr.score) as score, COUNT(*) as quiz_count
           FROM quiz_results qr JOIN quizzes q ON q.id = qr.quiz_id
           WHERE qr.completed_at >= NOW() - INTERVAL '30 days'{subject_filter}
           GROUP BY DATE(qr.completed_at) ORDER BY date""",
        params_base or None,
    )

    return {
        "totalStudents": total["c"],
        "averageScore": round(float(avg["avg"]), 1),
        "scoreDistribution": [{"range": r["range"], "count": r["count"]} for r in distribution],
        "commonGaps": [{"concept": g["concept"], "studentCount": g["student_count"], "severity": g["severity"]} for g in common_gaps],
        "weeklyTrend": [{"date": str(r["date"]), "score": float(r["score"]), "quizCount": r["quiz_count"]} for r in weekly],
    }
