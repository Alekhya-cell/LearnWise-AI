"""OpenAI integration for study gap detection, quiz generation, chat, and flashcards."""
import os
import json
from typing import Optional
from openai import OpenAI

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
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
    client = get_client()
    qa_summary = []
    for q, ans in zip(questions, answers):
        qa_summary.append({
            "question": q["text"][:100],
            "concept": q.get("concept", "Unknown"),
            "correct": ans == q["correct_answer"],
            "difficulty": q.get("difficulty", "medium"),
        })

    prompt = f"""You are an educational AI analyzing a student's quiz performance.

Quiz: {quiz_title}
Subject: {subject}
Score: {score:.1f}%

Questions answered:
{json.dumps(qa_summary, indent=2)}

Identify weak concepts (got wrong) and provide a brief encouraging 2-3 sentence analysis.

Respond with JSON:
{{"weak_concepts": ["concept1", "concept2"], "analysis": "Your analysis here"}}"""

    try:
        response = get_client().chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_tokens=500,
        )
        result = json.loads(response.choices[0].message.content)
        return result.get("weak_concepts", []), result.get("analysis", "")
    except Exception:
        weak = [q["concept"] for q, a in zip(questions, answers)
                if a != q["correct_answer"] and q.get("concept")]
        return list(set(weak)), f"Score: {score:.1f}%. Keep practicing to improve!"


def generate_gap_report(student_name: str, gaps_data: list[dict]) -> str:
    prompt = f"""You are an educational AI creating a learning gap report.

Student: {student_name}
Identified gaps:
{json.dumps(gaps_data, indent=2)}

Write a concise, encouraging 2-3 sentence summary of the student's learning gaps
and key recommendations for improvement. Be specific to the subjects and concepts mentioned."""

    try:
        response = get_client().chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return "Analysis complete. Focus on practicing the identified weak concepts regularly."


CODING_SUBJECTS = {
    "data structures & algorithms", "object-oriented programming",
    "database management systems", "operating systems", "computer networks",
    "c programming", "python programming", "java programming",
    "web development", "software engineering", "discrete mathematics",
    "computer organization",
}


def generate_quiz_questions(
    subject: str,
    topic: str,
    difficulty: str,
    count: int,
    weak_concepts: list[str] = None,
) -> list[dict]:
    focus = ""
    if weak_concepts:
        focus = f"\nFocus especially on these weak concepts: {', '.join(weak_concepts[:5])}"

    is_coding = subject.lower() in CODING_SUBJECTS

    difficulty_guidance = {
        "easy": "basic recall, definitions, simple facts",
        "medium": "application of concepts, moderate reasoning",
        "hard": "advanced problem-solving, edge cases, tricky scenarios",
    }.get(difficulty, "application of concepts")

    btech_note = ""
    if is_coding:
        btech_note = f"""
This is a B.Tech / Computer Science subject. Questions should be university-exam level.
Include code snippets in questions where appropriate (use plain text, e.g. "What is the output of: int x=5; x=x++ + ++x;").
Test deep understanding, not just definitions. Mix conceptual and output-based questions."""

    prompt = f"""Generate {count} multiple-choice quiz questions about "{topic}" in {subject}.
Difficulty: {difficulty} ({difficulty_guidance}){btech_note}{focus}

Rules:
- Each question has exactly 4 options
- Only one option is correct
- Explanation should clearly justify the correct answer
- Concept field names the specific CS concept being tested
- For coding subjects: include at least 30% code-output or code-tracing questions

Return JSON:
{{
  "questions": [
    {{
      "text": "Question text (can include code snippet if relevant)",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": 0,
      "explanation": "Clear explanation of why this answer is correct",
      "concept": "Specific concept being tested",
      "difficulty": "{difficulty}"
    }}
  ]
}}

correct_answer is the 0-based index of the correct option."""

    try:
        response = get_client().chat.completions.create(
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
    system_prompt = """You are StudyGap AI, a friendly and knowledgeable educational tutor.
Help students understand concepts, answer questions, and guide their learning.
Be encouraging, clear, and pedagogical. Use examples when helpful. Keep responses concise (2-4 paragraphs max)."""

    if subject_context:
        system_prompt += f"\nCurrent subject context: {subject_context}"
    if student_gaps:
        system_prompt += f"\nThis student has learning gaps in: {', '.join(student_gaps[:5])}. Address these when relevant."

    messages = [{"role": "system", "content": system_prompt}]
    for msg in chat_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_message})

    try:
        response = get_client().chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=800,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"I'm having trouble connecting right now. Please try again in a moment."


def generate_flashcards(
    subject: str,
    concepts: list[str],
    count: int,
) -> list[dict]:
    """Generate flashcards targeting specific weak concepts."""
    prompt = f"""Generate {count} educational flashcards for a student reviewing weak concepts.

Subject: {subject}
Weak concepts to target: {', '.join(concepts)}

Create cards that directly address these concepts. Mix question types:
- Definition cards ("What is X?")
- Application cards ("How is X used when...?")
- Comparison cards ("What's the difference between X and Y?")
- Example cards ("Give an example of X")

Return JSON:
{{
  "cards": [
    {{
      "front": "Question or prompt on the front of the card",
      "back": "Clear, concise answer on the back (2-4 sentences max)",
      "concept": "Which concept this card targets",
      "difficulty": "easy|medium|hard"
    }}
  ]
}}

Make the front side a clear question/prompt. Make the back side educational and easy to memorize."""

    try:
        response = get_client().chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_tokens=3000,
        )
        result = json.loads(response.choices[0].message.content)
        return result.get("cards", [])
    except Exception as e:
        raise RuntimeError(f"Failed to generate flashcards: {e}")
