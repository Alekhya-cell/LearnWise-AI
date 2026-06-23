"""Quiz routes with AI generation support."""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth import get_current_user_id
from app.database import execute, execute_one
from app.routers.users import _get_or_create_user

router = APIRouter(prefix="/quizzes", tags=["quizzes"])


def _serialize_quiz(q: dict) -> dict:
    return {
        "id": q["id"],
        "title": q["title"],
        "description": q.get("description"),
        "subjectId": q["subject_id"],
        "subjectName": q.get("subject_name", ""),
        "difficulty": q["difficulty"],
        "questionCount": q.get("question_count", 0),
        "timeLimit": q.get("time_limit"),
        "isAiGenerated": bool(q.get("is_ai_generated", False)),
        "createdAt": str(q["created_at"]),
    }


def _serialize_question(q: dict) -> dict:
    opts = q["options"] if isinstance(q["options"], list) else json.loads(q["options"])
    return {
        "id": q["id"],
        "text": q["text"],
        "options": opts,
        "correctAnswer": q["correct_answer"],
        "explanation": q.get("explanation"),
        "concept": q.get("concept"),
        "difficulty": q["difficulty"],
    }


@router.get("")
async def list_quizzes(
    subjectId: Optional[int] = Query(None),
    difficulty: Optional[str] = Query(None),
    clerk_id: str = Depends(get_current_user_id),
):
    query = """
        SELECT q.*, s.name as subject_name,
               COUNT(qs.id) as question_count
        FROM quizzes q
        JOIN subjects s ON s.id = q.subject_id
        LEFT JOIN questions qs ON qs.quiz_id = q.id
        WHERE 1=1
    """
    params = []
    if subjectId:
        query += " AND q.subject_id = %s"
        params.append(subjectId)
    if difficulty:
        query += " AND q.difficulty = %s"
        params.append(difficulty)
    query += " GROUP BY q.id, s.name ORDER BY q.created_at DESC"
    rows = execute(query, params or None)
    return [_serialize_quiz(r) for r in rows]


@router.post("/generate", status_code=201)
async def generate_quiz(
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    """AI-generate a personalized quiz."""
    from app.services.ai_service import generate_quiz_questions
    from app.routers.learning_gaps import _get_user_gap_concepts

    user = _get_or_create_user(clerk_id)
    subject = execute_one("SELECT * FROM subjects WHERE id = %s", (body["subjectId"],))
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    weak = []
    if body.get("focusOnGaps"):
        weak = _get_user_gap_concepts(user["id"], body["subjectId"])

    count = min(body.get("questionCount", 10), 20)
    try:
        questions_data = generate_quiz_questions(
            subject=subject["name"],
            topic=body["topic"],
            difficulty=body.get("difficulty", "medium"),
            count=count,
            weak_concepts=weak,
        )
    except RuntimeError as e:
        err = str(e)
        if "insufficient_quota" in err or "429" in err:
            raise HTTPException(
                status_code=402,
                detail="OpenAI API quota exceeded. Please top up your OpenAI account at platform.openai.com/account/billing and update your OPENAI_API_KEY secret.",
            )
        raise HTTPException(status_code=500, detail=f"AI generation failed: {err}")

    # Create quiz
    quiz = execute_one(
        """INSERT INTO quizzes (title, description, subject_id, creator_id, difficulty, is_ai_generated)
           VALUES (%s, %s, %s, %s, %s, TRUE) RETURNING *""",
        (f"AI Quiz: {body['topic']}", f"AI-generated quiz about {body['topic']}",
         body["subjectId"], user["id"], body.get("difficulty", "medium")),
    )

    # Insert questions
    for i, q in enumerate(questions_data):
        opts = json.dumps(q["options"])
        execute_one(
            """INSERT INTO questions (quiz_id, text, options, correct_answer, explanation, concept, difficulty, order_index)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (quiz["id"], q["text"], opts, q["correct_answer"],
             q.get("explanation"), q.get("concept"), q.get("difficulty", "medium"), i),
        )

    quiz["subject_name"] = subject["name"]
    quiz["question_count"] = len(questions_data)
    return _serialize_quiz(quiz)


@router.post("", status_code=201)
async def create_quiz(
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    user = _get_or_create_user(clerk_id)
    subject = execute_one("SELECT * FROM subjects WHERE id = %s", (body["subjectId"],))
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    quiz = execute_one(
        """INSERT INTO quizzes (title, description, subject_id, creator_id, difficulty, time_limit)
           VALUES (%s, %s, %s, %s, %s, %s) RETURNING *""",
        (body["title"], body.get("description"), body["subjectId"],
         user["id"], body.get("difficulty", "medium"), body.get("timeLimit")),
    )

    # Insert questions
    for i, q in enumerate(body.get("questions", [])):
        opts = json.dumps(q["options"])
        execute_one(
            """INSERT INTO questions (quiz_id, text, options, correct_answer, explanation, concept, difficulty, order_index)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (quiz["id"], q["text"], opts, q["correctAnswer"],
             q.get("explanation"), q.get("concept"), q.get("difficulty", "medium"), i),
        )

    quiz["subject_name"] = subject["name"]
    quiz["question_count"] = len(body.get("questions", []))
    return _serialize_quiz(quiz)


@router.get("/{quiz_id}")
async def get_quiz(
    quiz_id: int,
    clerk_id: str = Depends(get_current_user_id),
):
    quiz = execute_one(
        """SELECT q.*, s.name as subject_name
           FROM quizzes q JOIN subjects s ON s.id = q.subject_id
           WHERE q.id = %s""",
        (quiz_id,),
    )
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    questions = execute(
        "SELECT * FROM questions WHERE quiz_id = %s ORDER BY order_index",
        (quiz_id,),
    )
    return {
        **_serialize_quiz({**quiz, "question_count": len(questions)}),
        "questions": [_serialize_question(q) for q in questions],
    }


@router.put("/{quiz_id}")
async def update_quiz(
    quiz_id: int,
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    quiz = execute_one("SELECT * FROM quizzes WHERE id = %s", (quiz_id,))
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    updates = {}
    if "title" in body:
        updates["title"] = body["title"]
    if "description" in body:
        updates["description"] = body["description"]
    if "difficulty" in body:
        updates["difficulty"] = body["difficulty"]
    if "timeLimit" in body:
        updates["time_limit"] = body["timeLimit"]

    if not updates:
        subject = execute_one("SELECT name FROM subjects WHERE id = %s", (quiz["subject_id"],))
        quiz["subject_name"] = subject["name"] if subject else ""
        count = execute_one("SELECT COUNT(*) as c FROM questions WHERE quiz_id = %s", (quiz_id,))
        quiz["question_count"] = count["c"] if count else 0
        return _serialize_quiz(quiz)

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [quiz_id]
    updated = execute_one(
        f"UPDATE quizzes SET {set_clause}, updated_at = NOW() WHERE id = %s RETURNING *",
        values,
    )
    subject = execute_one("SELECT name FROM subjects WHERE id = %s", (updated["subject_id"],))
    updated["subject_name"] = subject["name"] if subject else ""
    count = execute_one("SELECT COUNT(*) as c FROM questions WHERE quiz_id = %s", (quiz_id,))
    updated["question_count"] = count["c"] if count else 0
    return _serialize_quiz(updated)


@router.delete("/{quiz_id}", status_code=204)
async def delete_quiz(
    quiz_id: int,
    clerk_id: str = Depends(get_current_user_id),
):
    execute("DELETE FROM quizzes WHERE id = %s", (quiz_id,))


@router.post("/{quiz_id}/attempt", status_code=201)
async def submit_quiz_attempt(
    quiz_id: int,
    body: dict,
    clerk_id: str = Depends(get_current_user_id),
):
    """Submit quiz answers, evaluate, trigger AI gap analysis."""
    from app.services.ai_service import analyze_quiz_results
    from app.routers.learning_gaps import _upsert_learning_gap

    user = _get_or_create_user(clerk_id)
    quiz = execute_one(
        "SELECT q.*, s.name as subject_name FROM quizzes q JOIN subjects s ON s.id = q.subject_id WHERE q.id = %s",
        (quiz_id,),
    )
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    questions = execute(
        "SELECT * FROM questions WHERE quiz_id = %s ORDER BY order_index",
        (quiz_id,),
    )

    answers = body.get("answers", [])
    correct = 0
    for q, a in zip(questions, answers):
        if a == q["correct_answer"]:
            correct += 1

    total = len(questions)
    score = (correct / total * 100) if total > 0 else 0.0

    # AI analysis
    weak_concepts, ai_analysis = analyze_quiz_results(
        quiz_title=quiz["title"],
        subject=quiz["subject_name"],
        questions=[{
            "text": q["text"],
            "correct_answer": q["correct_answer"],
            "concept": q.get("concept"),
            "difficulty": q["difficulty"],
        } for q in questions],
        answers=answers,
        score=score,
    )

    # Save result
    result = execute_one(
        """INSERT INTO quiz_results
           (quiz_id, student_id, score, total_questions, correct_answers, answers, time_taken, weak_concepts, ai_analysis)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING *""",
        (quiz_id, user["id"], score, total, correct,
         json.dumps(answers), body.get("timeTaken"),
         json.dumps(weak_concepts), ai_analysis),
    )

    # Upsert learning gaps for weak concepts
    for concept in weak_concepts:
        severity = "high" if score < 40 else "medium" if score < 70 else "low"
        _upsert_learning_gap(user["id"], quiz["subject_id"], concept, severity)

    return {
        "id": result["id"],
        "quizId": quiz_id,
        "quizTitle": quiz["title"],
        "subjectName": quiz["subject_name"],
        "score": float(result["score"]),
        "totalQuestions": total,
        "correctAnswers": correct,
        "timeTaken": result.get("time_taken"),
        "answers": answers,
        "weakConcepts": weak_concepts,
        "aiAnalysis": ai_analysis,
        "completedAt": str(result["completed_at"]),
    }
