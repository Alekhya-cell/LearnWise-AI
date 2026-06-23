"""OpenAI integration for study gap detection and chatbot tutor."""
import os
import json
from typing import Optional
from openai import OpenAI

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    """Get or create OpenAI client."""
    global _client
    if _client is None:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY environment variable is not set")
        _client = OpenAI(api_key=api_key)
    return _client


def analyze_quiz_results(
    quiz_title: str,
    subject: str,
    questions: list[dict],
    answers: list[int],
    score: float,
) -> tuple[list[str], str]:
    """
    Analyze quiz results to detect weak concepts.
    Returns (weak_concepts, ai_analysis).
    """
    client = get_client()

    # Build question-answer summary
    qa_summary = []
    for i, (q, ans) in enumerate(zip(questions, answers)):
        correct = q["correct_answer"]
        is_correct = ans == correct
        qa_summary.append({
            "question": q["text"][:100],
            "concept": q.get("concept", "Unknown"),
            "correct": is_correct,
            "difficulty": q.get("difficulty", "medium"),
        })

    prompt = f"""You are an educational AI analyzing a student's quiz performance.

Quiz: {quiz_title}
Subject: {subject}
Score: {score:.1f}%

Questions answered:
{json.dumps(qa_summary, indent=2)}

Analyze this student's performance and:
1. Identify weak concepts (concepts they got wrong)
2. Provide a brief, encouraging analysis (2-3 sentences)

Respond with JSON:
{{
  "weak_concepts": ["concept1", "concept2"],
  "analysis": "Your 2-3 sentence analysis here"
}}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_tokens=500,
        )
        result = json.loads(response.choices[0].message.content)
        return result.get("weak_concepts", []), result.get("analysis", "")
    except Exception as e:
        # Fallback: detect weak concepts from wrong answers
        weak = [q["concept"] for q, a in zip(questions, answers)
                if a != q["correct_answer"] and q.get("concept")]
        return list(set(weak)), f"Score: {score:.1f}%. Keep practicing to improve!"


def generate_gap_report(
    student_name: str,
    gaps_data: list[dict],
) -> str:
    """Generate a comprehensive gap analysis summary."""
    client = get_client()

    prompt = f"""You are an educational AI creating a learning gap report.

Student: {student_name}
Identified gaps:
{json.dumps(gaps_data, indent=2)}

Write a concise, encouraging 2-3 sentence summary of the student's learning gaps
and key recommendations for improvement. Be specific to the subjects and concepts mentioned."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return "Analysis complete. Focus on practicing the identified weak concepts regularly."


def generate_quiz_questions(
    subject: str,
    topic: str,
    difficulty: str,
    count: int,
    weak_concepts: list[str] = None,
) -> list[dict]:
    """Generate quiz questions using OpenAI."""
    client = get_client()

    focus = ""
    if weak_concepts:
        focus = f"\nFocus especially on these weak concepts: {', '.join(weak_concepts[:5])}"

    prompt = f"""Generate {count} multiple-choice quiz questions about {topic} in {subject}.
Difficulty: {difficulty}{focus}

Return JSON with this exact structure:
{{
  "questions": [
    {{
      "text": "Question text here?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": 0,
      "explanation": "Why this answer is correct",
      "concept": "Specific concept being tested",
      "difficulty": "{difficulty}"
    }}
  ]
}}

correct_answer is the 0-based index of the correct option. Make questions educational and clear."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_tokens=2000,
        )
        result = json.loads(response.choices[0].message.content)
        return result.get("questions", [])
    except Exception as e:
        raise RuntimeError(f"Failed to generate quiz questions: {e}")


def get_chat_response(
    user_message: str,
    chat_history: list[dict],
    subject_context: Optional[str],
    student_gaps: list[str] = None,
) -> str:
    """Get AI tutor response for student chat."""
    client = get_client()

    system_prompt = """You are StudyGap AI, a friendly and knowledgeable educational tutor.
Your role is to help students understand concepts, answer questions, and guide their learning.
Be encouraging, clear, and pedagogical. Use examples when helpful. Keep responses concise (2-4 paragraphs max)."""

    if subject_context:
        system_prompt += f"\nCurrent subject context: {subject_context}"

    if student_gaps:
        system_prompt += f"\nThis student has learning gaps in: {', '.join(student_gaps[:5])}. Try to address these when relevant."

    messages = [{"role": "system", "content": system_prompt}]

    # Add recent history (last 10 messages)
    for msg in chat_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=800,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"I'm having trouble connecting right now. Please try again in a moment. (Error: {e})"
