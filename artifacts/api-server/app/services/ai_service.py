"""
Rule-based study services — no external API required.
Quiz questions come from the built-in question bank.
Gap detection and chat use rule-based logic.
"""
import random
import re
from typing import Optional
from app.database import execute, execute_one


# ── Chat knowledge base ────────────────────────────────────────────────────────

_CHAT_KB: list[tuple[list[str], str]] = [
    # DSA
    (["time complexity", "big o", "o(n)", "o(log n)", "asymptotic"],
     "**Time Complexity** measures how an algorithm's runtime grows with input size.\n\n"
     "Common complexities (fastest → slowest):\n"
     "• **O(1)** — Constant: array access, hash lookup\n"
     "• **O(log n)** — Logarithmic: binary search\n"
     "• **O(n)** — Linear: simple loop\n"
     "• **O(n log n)** — Linearithmic: merge sort, heap sort\n"
     "• **O(n²)** — Quadratic: bubble/insertion/selection sort\n"
     "• **O(2ⁿ)** — Exponential: naive recursion (Fibonacci)\n\n"
     "**Tip:** Always aim for the lowest complexity for the given constraints."),

    (["binary search", "binary tree", "bst", "binary search tree"],
     "**Binary Search** works on sorted arrays, halving the search space each step → O(log n).\n\n"
     "```\nmid = (low + high) // 2\nif arr[mid] == target: found\nelif arr[mid] < target: low = mid + 1\nelse: high = mid - 1\n```\n\n"
     "**BST Property:** left child < parent < right child.\n"
     "• Search/Insert/Delete: O(log n) average, O(n) worst (skewed tree)\n"
     "• Inorder traversal gives sorted output."),

    (["linked list", "linked-list"],
     "**Linked List** — nodes connected via pointers. No random access (O(n) search).\n\n"
     "Types: Singly, Doubly, Circular.\n\n"
     "Key operations:\n"
     "• **Insert at head:** O(1) — update next pointer\n"
     "• **Insert at tail:** O(n) without tail pointer, O(1) with\n"
     "• **Delete node:** O(n) to find, O(1) to remove\n\n"
     "**Reversal trick:** Use 3 pointers — prev, curr, next."),

    (["sorting", "bubble sort", "merge sort", "quick sort", "insertion sort", "heap sort"],
     "**Sorting Algorithm Comparison:**\n\n"
     "| Algorithm | Best | Average | Worst | Stable? |\n"
     "|---|---|---|---|---|\n"
     "| Bubble | O(n) | O(n²) | O(n²) | Yes |\n"
     "| Insertion | O(n) | O(n²) | O(n²) | Yes |\n"
     "| Merge | O(n log n) | O(n log n) | O(n log n) | Yes |\n"
     "| Quick | O(n log n) | O(n log n) | O(n²) | No |\n"
     "| Heap | O(n log n) | O(n log n) | O(n log n) | No |\n\n"
     "**Use merge sort** when stability matters. **Use quick sort** for average-case speed."),

    (["dynamic programming", "dp", "memoization", "tabulation", "knapsack"],
     "**Dynamic Programming** solves problems by breaking them into overlapping subproblems.\n\n"
     "Two approaches:\n"
     "• **Memoization (top-down):** Recursive + cache results\n"
     "• **Tabulation (bottom-up):** Build solution iteratively\n\n"
     "Classic DP problems:\n"
     "• 0/1 Knapsack → dp[i][w] = max(dp[i-1][w], val[i] + dp[i-1][w-wt[i]])\n"
     "• Fibonacci → dp[n] = dp[n-1] + dp[n-2]\n"
     "• Longest Common Subsequence, Coin Change, Matrix Chain\n\n"
     "**Key:** Identify optimal substructure + overlapping subproblems."),

    (["stack", "queue", "deque"],
     "**Stack** (LIFO) — push/pop from top. Uses: undo, function calls, balanced parentheses.\n\n"
     "**Queue** (FIFO) — enqueue at rear, dequeue from front. Uses: BFS, scheduling.\n\n"
     "**Deque** (Double-ended queue) — insert/delete at both ends.\n\n"
     "Stack via two queues (interview favorite):\n"
     "• push: enqueue to q1\n"
     "• pop: move all from q1→q2 except last, swap queues"),

    (["graph", "bfs", "dfs", "breadth first", "depth first", "dijkstra"],
     "**Graph Traversals:**\n\n"
     "• **BFS** (Breadth-First): Uses queue, finds shortest path in unweighted graphs, O(V+E)\n"
     "• **DFS** (Depth-First): Uses stack/recursion, finds connected components, O(V+E)\n\n"
     "**Shortest Path Algorithms:**\n"
     "• **Dijkstra's** — weighted graphs, non-negative edges, O((V+E) log V) with min-heap\n"
     "• **Bellman-Ford** — handles negative edges, O(VE)\n"
     "• **Floyd-Warshall** — all pairs shortest path, O(V³)"),

    # OOP
    (["inheritance", "polymorphism", "encapsulation", "abstraction", "oop", "object oriented"],
     "**Four Pillars of OOP:**\n\n"
     "• **Encapsulation** — bundling data + methods; hide internal state via access modifiers\n"
     "• **Abstraction** — expose only what's needed; hide complexity (abstract classes, interfaces)\n"
     "• **Inheritance** — child class reuses parent's code; promotes reusability\n"
     "• **Polymorphism** — same interface, different behavior (overloading = compile-time, overriding = runtime)\n\n"
     "**Abstract class vs Interface:**\n"
     "• Abstract: can have concrete methods, single inheritance\n"
     "• Interface: all abstract (pre-Java 8), multiple implementation"),

    (["design pattern", "singleton", "factory", "observer", "solid"],
     "**Common Design Patterns:**\n\n"
     "**Creational:** How objects are created\n"
     "• Singleton — one instance globally\n"
     "• Factory — create objects without specifying exact class\n\n"
     "**Structural:** How objects are composed\n"
     "• Adapter, Decorator, Facade\n\n"
     "**Behavioral:** How objects communicate\n"
     "• Observer, Strategy, Command\n\n"
     "**SOLID Principles:**\n"
     "• S: Single Responsibility\n• O: Open/Closed\n• L: Liskov Substitution\n• I: Interface Segregation\n• D: Dependency Inversion"),

    # DBMS
    (["sql", "join", "select", "query", "database"],
     "**SQL Joins:**\n\n"
     "• **INNER JOIN** — only matching rows from both tables\n"
     "• **LEFT JOIN** — all rows from left + matches from right (NULL if no match)\n"
     "• **RIGHT JOIN** — all rows from right + matches from left\n"
     "• **FULL OUTER JOIN** — all rows from both\n\n"
     "```sql\nSELECT s.name, g.grade\nFROM students s\nINNER JOIN grades g ON s.id = g.student_id\nWHERE g.grade > 80;\n```\n\n"
     "**Always filter early** (WHERE before GROUP BY) for performance."),

    (["normalization", "1nf", "2nf", "3nf", "bcnf", "normal form"],
     "**Database Normalization** eliminates redundancy:\n\n"
     "• **1NF** — Atomic values, no repeating groups\n"
     "• **2NF** — 1NF + no partial dependencies (all non-key attrs depend on full PK)\n"
     "• **3NF** — 2NF + no transitive dependencies\n"
     "• **BCNF** — stricter 3NF, every determinant is a candidate key\n\n"
     "**Why normalize?** Prevents insert/update/delete anomalies.\n"
     "**When to denormalize?** When read performance is critical (data warehouses)."),

    (["acid", "transaction", "commit", "rollback"],
     "**ACID Properties** ensure reliable DB transactions:\n\n"
     "• **Atomicity** — all or nothing (COMMIT or ROLLBACK)\n"
     "• **Consistency** — DB moves from one valid state to another\n"
     "• **Isolation** — concurrent transactions don't interfere\n"
     "• **Durability** — committed data survives crashes (WAL logs)\n\n"
     "**Isolation Levels** (weakest → strongest):\n"
     "Read Uncommitted → Read Committed → Repeatable Read → Serializable\n\n"
     "More isolation = more locking = less concurrency."),

    # OS
    (["process", "thread", "scheduling", "cpu", "context switch"],
     "**Process vs Thread:**\n"
     "• Process = independent program with own memory space\n"
     "• Thread = lightweight, shares memory with other threads in same process\n\n"
     "**CPU Scheduling Algorithms:**\n"
     "• **FCFS** — First Come First Served; simple but convoy effect\n"
     "• **SJF** — Shortest Job First; optimal avg wait time, needs burst time estimate\n"
     "• **Round Robin** — time quantum; fair, good for time-sharing\n"
     "• **Priority** — higher priority runs first; risk of starvation (fix: aging)\n\n"
     "**Context Switch** = save/restore CPU state between processes."),

    (["deadlock", "mutex", "semaphore", "synchronization"],
     "**Deadlock** requires ALL 4 conditions simultaneously:\n"
     "1. Mutual Exclusion\n2. Hold & Wait\n3. No Preemption\n4. Circular Wait\n\n"
     "**Prevention:** Break any one condition.\n"
     "**Avoidance:** Banker's Algorithm.\n"
     "**Detection & Recovery:** Allow deadlock, detect with resource allocation graph.\n\n"
     "**Semaphore vs Mutex:**\n"
     "• Mutex — binary (0/1), only owner can release, used for mutual exclusion\n"
     "• Semaphore — counter, any thread can signal, used for signaling"),

    (["memory", "paging", "segmentation", "virtual memory", "page fault", "lru", "fifo"],
     "**Virtual Memory** allows processes to use more memory than physically available.\n\n"
     "**Paging:** Fixed-size blocks (pages). No external fragmentation.\n"
     "**Segmentation:** Variable-size logical units. No internal fragmentation.\n\n"
     "**Page Replacement Algorithms:**\n"
     "• **FIFO** — replace oldest page; Belady's anomaly possible\n"
     "• **LRU** — replace least recently used; optimal approximation\n"
     "• **Optimal** — replace page not needed longest; theoretical best\n\n"
     "**Page Fault** = referenced page not in RAM → load from disk."),

    # Networks
    (["osi", "layer", "tcp", "udp", "protocol"],
     "**OSI 7 Layers** (bottom to top):\n"
     "1. Physical — bits over wire\n"
     "2. Data Link — MAC, frames, error detection (Ethernet)\n"
     "3. Network — IP addressing, routing\n"
     "4. Transport — TCP/UDP, port numbers\n"
     "5. Session — manage sessions\n"
     "6. Presentation — encryption, encoding\n"
     "7. Application — HTTP, FTP, DNS, SMTP\n\n"
     "**TCP vs UDP:**\n"
     "• TCP: reliable, ordered, connection-oriented, slower (HTTP, FTP, SSH)\n"
     "• UDP: unreliable, fast, connectionless (DNS, streaming, gaming)"),

    (["http", "https", "rest", "api", "status code"],
     "**HTTP Methods:**\n"
     "• GET — retrieve data (safe, idempotent)\n"
     "• POST — create new resource\n"
     "• PUT — replace resource completely\n"
     "• PATCH — partial update\n"
     "• DELETE — remove resource\n\n"
     "**Common Status Codes:**\n"
     "• 200 OK, 201 Created, 204 No Content\n"
     "• 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found\n"
     "• 500 Internal Server Error, 503 Service Unavailable\n\n"
     "**REST Principles:** Stateless, uniform interface, resource-based URLs."),

    # Python
    (["python", "list", "dict", "tuple", "comprehension", "lambda", "decorator"],
     "**Python Quick Reference:**\n\n"
     "List comprehension: `[x*2 for x in range(10) if x % 2 == 0]`\n\n"
     "Lambda: `square = lambda x: x**2`\n\n"
     "Decorator pattern:\n"
     "```python\ndef log(func):\n    def wrapper(*args):\n        print('Calling', func.__name__)\n        return func(*args)\n    return wrapper\n\n@log\ndef greet(): print('Hello')\n```\n\n"
     "**Mutable vs Immutable:** list/dict/set are mutable; tuple/str/int are immutable."),

    (["generator", "iterator", "yield", "async", "asyncio"],
     "**Generators** produce values lazily (memory efficient):\n"
     "```python\ndef fibonacci():\n    a, b = 0, 1\n    while True:\n        yield a\n        a, b = b, a + b\n```\n\n"
     "**Iterator Protocol:** `__iter__` + `__next__` methods.\n\n"
     "**Async/Await** (asyncio):\n"
     "```python\nasync def fetch_data():\n    await asyncio.sleep(1)\n    return 'data'\n```\n"
     "Use when doing I/O-bound work (network, file) — not CPU-bound."),

    # C Programming
    (["pointer", "malloc", "free", "memory leak", "null pointer", "dangling"],
     "**Pointers in C:**\n"
     "```c\nint x = 10;\nint *p = &x;  // p stores address of x\n*p = 20;      // dereference: changes x to 20\n```\n\n"
     "**Dynamic Memory:**\n"
     "```c\nint *arr = (int*)malloc(n * sizeof(int));\nif (arr == NULL) { /* allocation failed */ }\nfree(arr);  // always free!\narr = NULL; // prevent dangling pointer\n```\n\n"
     "**Common pitfalls:**\n"
     "• Memory leak — malloc without free\n"
     "• Dangling pointer — using pointer after free\n"
     "• Buffer overflow — writing beyond array bounds"),

    # Generic helpful responses
    (["help", "how do i", "explain", "what is", "tell me about"],
     "I'm your **StudyGap AI Tutor**! I can help you with:\n\n"
     "• 💻 **CS Topics:** DSA, OOP, DBMS, OS, Networks, C, Python, Java\n"
     "• 📐 **Math:** Algebra, Calculus, Discrete Mathematics\n"
     "• 🌐 **Web Development:** HTML/CSS, JavaScript, React, APIs\n\n"
     "Just ask me about any concept — like:\n"
     "• 'Explain binary search'\n• 'How does TCP work?'\n• 'What is normalization?'\n• 'Difference between stack and queue'\n\n"
     "I'll give you a clear, exam-ready explanation!"),

    (["exam", "tips", "how to study", "study tips", "prepare"],
     "**Exam Preparation Tips:**\n\n"
     "1. **Active recall** — test yourself instead of just re-reading\n"
     "2. **Spaced repetition** — review material at increasing intervals (that's what your flashcards do!)\n"
     "3. **Practice problems** — especially for DSA and DBMS\n"
     "4. **Understand, don't memorize** — explain concepts in your own words\n"
     "5. **Focus on gaps** — your learning gap report shows exactly what to review\n"
     "6. **Past papers** — familiarize yourself with question patterns\n\n"
     "Take a quiz → check your gaps → use flashcards → repeat!"),
]


def _rule_based_chat(message: str, student_gaps: list[str] = None) -> str:
    msg_lower = message.lower()

    # Find best matching KB entry
    best_entry = None
    best_score = 0
    for keywords, response in _CHAT_KB:
        score = sum(1 for kw in keywords if kw in msg_lower)
        if score > best_score:
            best_score = score
            best_entry = response

    if best_entry and best_score > 0:
        return best_entry

    # Gap-aware fallback
    if student_gaps:
        topics = ", ".join(student_gaps[:3])
        return (
            f"Great question! Based on your learning profile, you have gaps in: **{topics}**.\n\n"
            "I recommend reviewing those concepts first. You can:\n"
            "• Take a focused quiz on any of those topics\n"
            "• Generate flashcards for spaced repetition review\n"
            "• Ask me to explain any specific concept (e.g. 'explain binary trees')"
        )

    return (
        "I'm your **StudyGap AI Tutor**! Ask me about any CS or academic concept.\n\n"
        "For example:\n"
        "• 'Explain dynamic programming'\n"
        "• 'How does ACID work in databases?'\n"
        "• 'Difference between process and thread'\n"
        "• 'What is polymorphism?'"
    )


# ── Quiz generation from question bank ────────────────────────────────────────

def generate_quiz_questions(
    subject: str,
    topic: str,
    difficulty: str,
    count: int,
    weak_concepts: list[str] = None,
    subject_id: int = None,
) -> list[dict]:
    """Select questions from the question bank for the given subject/topic."""
    import json as _json

    params = []
    query = "SELECT * FROM question_bank WHERE 1=1"

    if subject_id:
        query += " AND subject_id = %s"
        params.append(subject_id)

    if difficulty:
        query += " AND difficulty = %s"
        params.append(difficulty)

    if topic:
        topic_pattern = f"%{topic}%"
        query += " AND (topic ILIKE %s OR concept ILIKE %s OR text ILIKE %s)"
        params.extend([topic_pattern, topic_pattern, topic_pattern])

    query += " ORDER BY RANDOM() LIMIT %s"
    params.append(count * 3)  # fetch extra for shuffling

    rows = execute(query, params) if params else []

    # If not enough, relax topic filter
    if len(rows) < count and topic and subject_id:
        fallback = execute(
            "SELECT * FROM question_bank WHERE subject_id = %s AND difficulty = %s ORDER BY RANDOM() LIMIT %s",
            (subject_id, difficulty, count * 2),
        )
        seen_ids = {r["id"] for r in rows}
        rows += [r for r in fallback if r["id"] not in seen_ids]

    # If still not enough, grab any from subject
    if len(rows) < count and subject_id:
        fallback2 = execute(
            "SELECT * FROM question_bank WHERE subject_id = %s ORDER BY RANDOM() LIMIT %s",
            (subject_id, count * 2),
        )
        seen_ids = {r["id"] for r in rows}
        rows += [r for r in fallback2 if r["id"] not in seen_ids]

    # Shuffle and trim to count
    random.shuffle(rows)
    selected = rows[:count]

    if not selected:
        raise RuntimeError(
            f"No questions found for subject '{subject}' with difficulty '{difficulty}'. "
            "The question bank may not have entries for this subject yet."
        )

    results = []
    for r in selected:
        opts = r["options"] if isinstance(r["options"], list) else _json.loads(r["options"])
        results.append({
            "text": r["text"],
            "options": opts,
            "correct_answer": r["correct_answer"],
            "explanation": r.get("explanation", ""),
            "concept": r.get("concept", ""),
            "difficulty": r.get("difficulty", difficulty),
        })
    return results


# ── Gap analysis (rule-based) ──────────────────────────────────────────────────

def analyze_quiz_results(
    quiz_title: str,
    subject: str,
    questions: list[dict],
    answers: list[int],
    score: float,
) -> tuple[list[str], str]:
    """Identify weak concepts from wrong answers — no AI needed."""
    weak = []
    for q, ans in zip(questions, answers):
        if ans != q.get("correct_answer"):
            concept = q.get("concept", "").strip()
            if concept and concept not in weak:
                weak.append(concept)

    if score >= 90:
        analysis = f"Excellent work! You scored {score:.1f}% on {quiz_title}. Keep up the great performance!"
    elif score >= 75:
        analysis = f"Good job on {quiz_title} with {score:.1f}%! Review the flagged concepts to reach mastery."
    elif score >= 50:
        analysis = f"You scored {score:.1f}% on {quiz_title}. Focus on the weak areas identified — consistent practice will help."
    else:
        analysis = f"You scored {score:.1f}% on {quiz_title}. Don't be discouraged — use your flashcards and AI tutor to strengthen these concepts."

    if weak:
        analysis += f" Key areas to revisit: {', '.join(weak[:3])}."

    return weak, analysis


def generate_gap_report(student_name: str, gaps_data: list[dict]) -> str:
    if not gaps_data:
        return f"{student_name} has no outstanding learning gaps. Keep taking quizzes to track your progress!"

    high = [g for g in gaps_data if g.get("severity") == "high"]
    med = [g for g in gaps_data if g.get("severity") == "medium"]

    parts = []
    if high:
        parts.append(f"High-priority gaps: {', '.join(g['concept'] for g in high[:3])}")
    if med:
        parts.append(f"Medium-priority areas: {', '.join(g['concept'] for g in med[:3])}")

    base = f"{student_name} has {len(gaps_data)} identified learning gap(s). " + ". ".join(parts) + "."
    base += " Use flashcards and targeted quizzes to address these systematically."
    return base


# ── Chat ───────────────────────────────────────────────────────────────────────

def get_chat_response(
    user_message: str,
    chat_history: list[dict],
    subject_context: Optional[str],
    student_gaps: list[str] = None,
) -> str:
    return _rule_based_chat(user_message, student_gaps)


# ── Flashcard generation from question bank ────────────────────────────────────

def generate_flashcards(
    subject: str,
    concepts: list[str],
    count: int,
    subject_id: int = None,
) -> list[dict]:
    """Generate flashcards from the question bank questions."""
    import json as _json

    rows = []
    if subject_id and concepts:
        for concept in concepts:
            hits = execute(
                "SELECT * FROM question_bank WHERE subject_id = %s AND concept ILIKE %s ORDER BY RANDOM() LIMIT 5",
                (subject_id, f"%{concept}%"),
            )
            rows.extend(hits)

    # Fill remaining with any from subject
    if len(rows) < count and subject_id:
        seen = {r["id"] for r in rows}
        extras = execute(
            "SELECT * FROM question_bank WHERE subject_id = %s ORDER BY RANDOM() LIMIT %s",
            (subject_id, count * 2),
        )
        rows.extend(r for r in extras if r["id"] not in seen)

    random.shuffle(rows)
    selected = rows[:count]

    if not selected:
        # Fallback: generate generic cards from concept names
        cards = []
        for concept in concepts[:count]:
            cards.append({
                "front": f"What is {concept}? Explain with an example.",
                "back": f"Review your notes on **{concept}** in {subject}. "
                        f"Focus on: definition, how it works, and a practical example.",
                "concept": concept,
                "difficulty": "medium",
            })
        return cards

    cards = []
    for r in selected:
        opts = r["options"] if isinstance(r["options"], list) else _json.loads(r["options"])
        correct_idx = r["correct_answer"]
        correct_text = opts[correct_idx] if 0 <= correct_idx < len(opts) else "See explanation"
        cards.append({
            "front": r["text"],
            "back": f"**Answer:** {correct_text}\n\n{r.get('explanation', '')}".strip(),
            "concept": r.get("concept", ""),
            "difficulty": r.get("difficulty", "medium"),
        })
    return cards
