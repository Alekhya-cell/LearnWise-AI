"""Dashboard routes for student and teacher views."""
import json
from fastapi import APIRouter, Depends
from app.auth import get_current_user_id
from app.database import execute, execute_one
from app.routers.users import _get_or_create_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/student")
async def get_student_dashboard(clerk_id: str = Depends(get_current_user_id)):
    user = _get_or_create_user(clerk_id)
    uid = user["id"]

    # Total quizzes and average score
    stats = execute_one(
        """SELECT COUNT(*) as total, COALESCE(AVG(score), 0) as avg_score
           FROM quiz_results WHERE student_id = %s""",
        (uid,),
    )

    # Active gaps count
    gap_count = execute_one(
        "SELECT COUNT(*) as c FROM learning_gaps WHERE student_id = %s AND resolved = FALSE",
        (uid,),
    )

    # Streak calculation
    from datetime import date, timedelta
    result_dates = set()
    for r in execute(
        "SELECT DISTINCT DATE(completed_at) as d FROM quiz_results WHERE student_id = %s",
        (uid,),
    ):
        result_dates.add(str(r["d"]))
    streak = 0
    check = date.today()
    while str(check) in result_dates:
        streak += 1
        check -= timedelta(days=1)

    # Recent results
    recent = execute(
        """SELECT qr.*, q.title as quiz_title, s.name as subject_name
           FROM quiz_results qr
           JOIN quizzes q ON q.id = qr.quiz_id
           JOIN subjects s ON s.id = q.subject_id
           WHERE qr.student_id = %s ORDER BY qr.completed_at DESC LIMIT 5""",
        (uid,),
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

    # Top gaps
    top_gaps = execute(
        """SELECT lg.*, s.name as subject_name
           FROM learning_gaps lg JOIN subjects s ON s.id = lg.subject_id
           WHERE lg.student_id = %s AND lg.resolved = FALSE
           ORDER BY lg.severity DESC, lg.occurrences DESC LIMIT 5""",
        (uid,),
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

    # Subject progress
    subject_prog = execute(
        """SELECT q.subject_id, s.name as subject_name,
                  AVG(qr.score) as avg_score,
                  COUNT(DISTINCT qr.id) as quiz_count,
                  COUNT(DISTINCT lg.id) as gap_count
           FROM quiz_results qr
           JOIN quizzes q ON q.id = qr.quiz_id
           JOIN subjects s ON s.id = q.subject_id
           LEFT JOIN learning_gaps lg ON lg.student_id = qr.student_id
             AND lg.subject_id = q.subject_id AND lg.resolved = FALSE
           WHERE qr.student_id = %s
           GROUP BY q.subject_id, s.name""",
        (uid,),
    )

    # Weekly progress
    weekly = execute(
        """SELECT DATE(completed_at) as date, AVG(score) as score, COUNT(*) as quiz_count
           FROM quiz_results WHERE student_id = %s
             AND completed_at >= NOW() - INTERVAL '7 days'
           GROUP BY DATE(completed_at) ORDER BY date""",
        (uid,),
    )

    return {
        "totalQuizzes": stats["total"],
        "averageScore": round(float(stats["avg_score"]), 1),
        "activeGaps": gap_count["c"],
        "streak": streak,
        "recentResults": [_ser_result(r) for r in recent],
        "topGaps": [_ser_gap(g) for g in top_gaps],
        "subjectProgress": [{
            "subjectId": r["subject_id"],
            "subjectName": r["subject_name"],
            "averageScore": round(float(r["avg_score"]), 1),
            "quizCount": r["quiz_count"],
            "gaps": r["gap_count"],
            "trend": "stable",
        } for r in subject_prog],
        "weeklyProgress": [{
            "date": str(r["date"]),
            "score": float(r["score"]),
            "quizCount": r["quiz_count"],
        } for r in weekly],
    }


@router.get("/teacher")
async def get_teacher_dashboard(clerk_id: str = Depends(get_current_user_id)):
    # Total students
    students = execute_one(
        "SELECT COUNT(*) as c FROM users WHERE role = 'student'", ()
    )
    quizzes = execute_one("SELECT COUNT(*) as c FROM quizzes", ())
    class_avg = execute_one(
        "SELECT COALESCE(AVG(score), 0) as avg FROM quiz_results", ()
    )
    active_gaps = execute_one(
        "SELECT COUNT(*) as c FROM learning_gaps WHERE resolved = FALSE", ()
    )

    # Recent activity
    activity = execute(
        """SELECT qr.id, 'quiz_attempt' as type,
                  CONCAT(COALESCE(u.first_name, ''), ' ', COALESCE(u.last_name, '')) as student_name,
                  qr.score, qr.completed_at as created_at,
                  CONCAT('Completed quiz: ', q.title) as description
           FROM quiz_results qr
           JOIN users u ON u.id = qr.student_id
           JOIN quizzes q ON q.id = qr.quiz_id
           ORDER BY qr.completed_at DESC LIMIT 10""",
    )

    # Subject breakdown
    subjects = execute(
        """SELECT q.subject_id, s.name as subject_name,
                  COALESCE(AVG(qr.score), 0) as avg_score,
                  COUNT(DISTINCT qr.student_id) as student_count,
                  COUNT(DISTINCT qr.id) as quiz_count,
                  COUNT(DISTINCT lg.id) as gap_count
           FROM quizzes q
           JOIN subjects s ON s.id = q.subject_id
           LEFT JOIN quiz_results qr ON qr.quiz_id = q.id
           LEFT JOIN learning_gaps lg ON lg.subject_id = q.subject_id AND lg.resolved = FALSE
           GROUP BY q.subject_id, s.name""",
    )

    # Top students (by avg score)
    top_students = execute(
        """SELECT u.id, u.email, u.first_name, u.last_name, u.grade,
                  COALESCE(AVG(qr.score), 0) as avg_score,
                  COUNT(DISTINCT qr.id) as total_quizzes,
                  COUNT(DISTINCT lg.id) as active_gaps,
                  MAX(qr.completed_at) as last_active
           FROM users u
           LEFT JOIN quiz_results qr ON qr.student_id = u.id
           LEFT JOIN learning_gaps lg ON lg.student_id = u.id AND lg.resolved = FALSE
           WHERE u.role = 'student'
           GROUP BY u.id ORDER BY avg_score DESC LIMIT 5""",
    )

    def _ser_student(s):
        return {
            "id": s["id"], "email": s["email"],
            "firstName": s.get("first_name"), "lastName": s.get("last_name"),
            "grade": s.get("grade"), "averageScore": round(float(s["avg_score"]), 1),
            "totalQuizzes": s["total_quizzes"], "activeGaps": s["active_gaps"],
            "lastActive": str(s["last_active"]) if s.get("last_active") else None,
        }

    # At-risk students (lowest scores, most gaps)
    at_risk = execute(
        """SELECT u.id, u.email, u.first_name, u.last_name, u.grade,
                  COALESCE(AVG(qr.score), 0) as avg_score,
                  COUNT(DISTINCT qr.id) as total_quizzes,
                  COUNT(DISTINCT lg.id) as active_gaps,
                  MAX(qr.completed_at) as last_active
           FROM users u
           LEFT JOIN quiz_results qr ON qr.student_id = u.id
           LEFT JOIN learning_gaps lg ON lg.student_id = u.id AND lg.resolved = FALSE
           WHERE u.role = 'student'
           GROUP BY u.id HAVING AVG(qr.score) < 70 OR COUNT(DISTINCT lg.id) > 2
           ORDER BY active_gaps DESC LIMIT 5""",
    )

    return {
        "totalStudents": students["c"],
        "totalQuizzes": quizzes["c"],
        "classAverageScore": round(float(class_avg["avg"]), 1),
        "activeGaps": active_gaps["c"],
        "recentActivity": [{
            "id": a["id"], "type": a["type"], "description": a["description"],
            "studentName": a.get("student_name", "").strip() or None,
            "score": float(a["score"]) if a.get("score") else None,
            "createdAt": str(a["created_at"]),
        } for a in activity],
        "subjectBreakdown": [{
            "subjectId": s["subject_id"], "subjectName": s["subject_name"],
            "averageScore": round(float(s["avg_score"]), 1),
            "studentCount": s["student_count"], "quizCount": s["quiz_count"], "gapCount": s["gap_count"],
        } for s in subjects],
        "topStudents": [_ser_student(s) for s in top_students],
        "atRiskStudents": [_ser_student(s) for s in at_risk],
    }
