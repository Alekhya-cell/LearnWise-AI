#!/usr/bin/env python3
"""
Seed the question bank with real B.Tech / CS questions.
Run: python seed_questions.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from app.database import execute, execute_one

def get_subject_id(name: str) -> int | None:
    row = execute_one("SELECT id FROM subjects WHERE name = %s", (name,))
    return row["id"] if row else None

QUESTIONS: list[dict] = [
    # ── Data Structures & Algorithms ────────────────────────────────────────
    {"subject": "Data Structures & Algorithms", "topic": "Arrays", "difficulty": "easy",
     "concept": "Array Indexing",
     "text": "What is the time complexity of accessing an element in an array by index?",
     "options": ["O(n)", "O(log n)", "O(1)", "O(n²)"],
     "correct_answer": 2,
     "explanation": "Array elements are stored in contiguous memory, so index-based access is O(1) — constant time."},

    {"subject": "Data Structures & Algorithms", "topic": "Arrays", "difficulty": "medium",
     "concept": "Array Rotation",
     "text": "An array is rotated k times to the right. What is the new index of the element originally at index i (array size n)?",
     "options": ["(i + k) % n", "(i - k + n) % n", "(i * k) % n", "(i + k) / n"],
     "correct_answer": 0,
     "explanation": "Rotating right by k shifts each element forward by k positions. New index = (i + k) % n handles wrap-around."},

    {"subject": "Data Structures & Algorithms", "topic": "Linked Lists", "difficulty": "easy",
     "concept": "Linked List Operations",
     "text": "What is the time complexity of inserting a node at the beginning of a singly linked list?",
     "options": ["O(n)", "O(n²)", "O(log n)", "O(1)"],
     "correct_answer": 3,
     "explanation": "Inserting at the head only requires updating the head pointer and the new node's next pointer — O(1)."},

    {"subject": "Data Structures & Algorithms", "topic": "Linked Lists", "difficulty": "medium",
     "concept": "Cycle Detection",
     "text": "Which algorithm is used to detect a cycle in a linked list in O(n) time and O(1) space?",
     "options": ["Kruskal's Algorithm", "Floyd's Cycle Detection (Tortoise and Hare)", "Bellman-Ford", "Kadane's Algorithm"],
     "correct_answer": 1,
     "explanation": "Floyd's algorithm uses two pointers (slow and fast). If they meet, a cycle exists. Time: O(n), Space: O(1)."},

    {"subject": "Data Structures & Algorithms", "topic": "Stacks", "difficulty": "easy",
     "concept": "Stack LIFO",
     "text": "A stack follows which principle?",
     "options": ["FIFO (First In First Out)", "LIFO (Last In First Out)", "FILO (First In Last Out)", "Both FIFO and LIFO"],
     "correct_answer": 1,
     "explanation": "A stack is Last In First Out (LIFO) — the last element pushed is the first to be popped."},

    {"subject": "Data Structures & Algorithms", "topic": "Trees", "difficulty": "medium",
     "concept": "Binary Search Tree",
     "text": "In a Binary Search Tree (BST), for every node N: which statement is correct?",
     "options": [
         "Left subtree values > N and right subtree values < N",
         "Left subtree values < N and right subtree values > N",
         "All subtree values equal N",
         "BST has no ordering constraint"
     ],
     "correct_answer": 1,
     "explanation": "BST property: left child < parent < right child. Inorder traversal of a BST gives sorted output."},

    {"subject": "Data Structures & Algorithms", "topic": "Trees", "difficulty": "hard",
     "concept": "Tree Traversal",
     "text": "Given BST with values inserted in order: 50, 30, 70, 20, 40, 60, 80. What is the inorder traversal output?",
     "options": ["50 30 70 20 40 60 80", "20 30 40 50 60 70 80", "20 40 30 60 80 70 50", "50 70 80 60 30 40 20"],
     "correct_answer": 1,
     "explanation": "Inorder traversal (Left-Root-Right) of a BST always produces sorted ascending output: 20 30 40 50 60 70 80."},

    {"subject": "Data Structures & Algorithms", "topic": "Sorting", "difficulty": "easy",
     "concept": "Sorting Complexity",
     "text": "Which sorting algorithm has the best worst-case time complexity?",
     "options": ["Bubble Sort", "Quick Sort", "Merge Sort", "Insertion Sort"],
     "correct_answer": 2,
     "explanation": "Merge Sort always runs in O(n log n) even in the worst case. Quick Sort degrades to O(n²) with bad pivot choices."},

    {"subject": "Data Structures & Algorithms", "topic": "Sorting", "difficulty": "medium",
     "concept": "Quick Sort",
     "text": "What is the worst-case time complexity of Quick Sort and when does it occur?",
     "options": [
         "O(n log n) — always",
         "O(n²) — when pivot is always the median",
         "O(n²) — when the array is already sorted and pivot is first/last element",
         "O(n) — when array is sorted"
     ],
     "correct_answer": 2,
     "explanation": "Quick Sort degrades to O(n²) when the pivot is always the smallest or largest (e.g., sorted array with first/last element as pivot), causing maximally unbalanced partitions."},

    {"subject": "Data Structures & Algorithms", "topic": "Dynamic Programming", "difficulty": "medium",
     "concept": "Memoization",
     "text": "What is the time complexity of computing the n-th Fibonacci number using memoization?",
     "options": ["O(2ⁿ)", "O(n²)", "O(n)", "O(log n)"],
     "correct_answer": 2,
     "explanation": "With memoization, each Fibonacci value is computed once and cached. There are n unique subproblems → O(n) time."},

    {"subject": "Data Structures & Algorithms", "topic": "Graphs", "difficulty": "medium",
     "concept": "BFS vs DFS",
     "text": "Which graph traversal algorithm is best suited for finding the shortest path in an unweighted graph?",
     "options": ["DFS (Depth First Search)", "BFS (Breadth First Search)", "Dijkstra's Algorithm", "Bellman-Ford"],
     "correct_answer": 1,
     "explanation": "BFS explores nodes level by level, guaranteeing the shortest path in terms of number of edges in an unweighted graph."},

    {"subject": "Data Structures & Algorithms", "topic": "Hashing", "difficulty": "medium",
     "concept": "Hash Collision",
     "text": "Which technique resolves hash collisions by storing multiple elements in the same bucket using a linked list?",
     "options": ["Open Addressing", "Linear Probing", "Chaining (Separate Chaining)", "Double Hashing"],
     "correct_answer": 2,
     "explanation": "Chaining stores all elements that hash to the same index in a linked list at that index. It handles collisions cleanly but uses extra memory."},

    # ── Object-Oriented Programming ─────────────────────────────────────────
    {"subject": "Object-Oriented Programming", "topic": "Inheritance", "difficulty": "easy",
     "concept": "Inheritance Types",
     "text": "Which type of inheritance is NOT supported directly in Java (but is in C++)?",
     "options": ["Single Inheritance", "Multilevel Inheritance", "Multiple Inheritance (with classes)", "Hierarchical Inheritance"],
     "correct_answer": 2,
     "explanation": "Java does not support multiple class inheritance to avoid the Diamond Problem. It only supports multiple interface implementation."},

    {"subject": "Object-Oriented Programming", "topic": "Polymorphism", "difficulty": "medium",
     "concept": "Method Overriding",
     "text": "What is the output of the following Java code?\n\nclass A { void show() { System.out.println('A'); } }\nclass B extends A { void show() { System.out.println('B'); } }\nA obj = new B(); obj.show();",
     "options": ["A", "B", "Compilation Error", "Runtime Error"],
     "correct_answer": 1,
     "explanation": "This is runtime polymorphism. The actual object is of type B, so B's overridden show() is called — prints 'B'. The reference type is A, but method binding is dynamic."},

    {"subject": "Object-Oriented Programming", "topic": "Abstraction", "difficulty": "medium",
     "concept": "Abstract Class vs Interface",
     "text": "Which statement about abstract classes in Java is TRUE?",
     "options": [
         "An abstract class cannot have any concrete (non-abstract) methods",
         "A class can extend multiple abstract classes",
         "An abstract class can have constructors and concrete methods",
         "Abstract classes cannot have fields/variables"
     ],
     "correct_answer": 2,
     "explanation": "Abstract classes CAN have constructors, concrete methods, and fields. They cannot be instantiated directly. A class can only extend ONE abstract class (single inheritance)."},

    {"subject": "Object-Oriented Programming", "topic": "Encapsulation", "difficulty": "easy",
     "concept": "Access Modifiers",
     "text": "Which access modifier makes a class member accessible ONLY within the same class?",
     "options": ["public", "protected", "default (package-private)", "private"],
     "correct_answer": 3,
     "explanation": "private members are only accessible within the same class. This is the most restrictive access level."},

    {"subject": "Object-Oriented Programming", "topic": "Design Patterns", "difficulty": "hard",
     "concept": "Singleton Pattern",
     "text": "In the Singleton design pattern, what ensures only one instance is created in a multithreaded environment?",
     "options": [
         "Using public constructor",
         "Using double-checked locking with volatile keyword",
         "Creating instance in a subclass",
         "Using abstract methods"
     ],
     "correct_answer": 1,
     "explanation": "Double-checked locking with 'volatile' prevents multiple threads from creating separate instances simultaneously. The volatile keyword prevents CPU instruction reordering."},

    {"subject": "Object-Oriented Programming", "topic": "Constructors", "difficulty": "medium",
     "concept": "Constructor Overloading",
     "text": "What is constructor overloading in Java?",
     "options": [
         "Calling the parent class constructor",
         "Having multiple constructors with different parameter lists in the same class",
         "Overriding the parent class constructor",
         "Using default values in a single constructor"
     ],
     "correct_answer": 1,
     "explanation": "Constructor overloading means having multiple constructors in the same class, each with a different number or type of parameters. The compiler selects the appropriate one at compile time."},

    # ── Database Management Systems ──────────────────────────────────────────
    {"subject": "Database Management Systems", "topic": "SQL", "difficulty": "easy",
     "concept": "SQL SELECT",
     "text": "Which SQL clause is used to filter rows based on a condition?",
     "options": ["ORDER BY", "GROUP BY", "WHERE", "HAVING"],
     "correct_answer": 2,
     "explanation": "WHERE filters individual rows before grouping. HAVING filters after grouping (used with GROUP BY)."},

    {"subject": "Database Management Systems", "topic": "SQL Joins", "difficulty": "medium",
     "concept": "SQL Joins",
     "text": "Which JOIN returns all rows from the left table and matching rows from the right table (NULL if no match)?",
     "options": ["INNER JOIN", "RIGHT JOIN", "FULL OUTER JOIN", "LEFT JOIN"],
     "correct_answer": 3,
     "explanation": "LEFT JOIN returns all records from the left table, and matched records from the right. If no match, NULL is returned for right table columns."},

    {"subject": "Database Management Systems", "topic": "Normalization", "difficulty": "medium",
     "concept": "Second Normal Form",
     "text": "A table is in 2NF if it is in 1NF and:",
     "options": [
         "Has no repeating groups",
         "Every non-key attribute is fully functionally dependent on the entire primary key",
         "Has no transitive dependencies",
         "Every determinant is a candidate key"
     ],
     "correct_answer": 1,
     "explanation": "2NF eliminates partial dependencies — every non-key attribute must depend on the FULL primary key, not just part of it (relevant for composite keys)."},

    {"subject": "Database Management Systems", "topic": "Transactions", "difficulty": "medium",
     "concept": "ACID Properties",
     "text": "Which ACID property ensures that a transaction either completes fully or not at all?",
     "options": ["Consistency", "Isolation", "Durability", "Atomicity"],
     "correct_answer": 3,
     "explanation": "Atomicity guarantees 'all or nothing'. If any part of a transaction fails, all changes are rolled back, leaving the DB unchanged."},

    {"subject": "Database Management Systems", "topic": "Indexing", "difficulty": "hard",
     "concept": "B+ Tree Index",
     "text": "Why are B+ Trees preferred over B-Trees for database indexing?",
     "options": [
         "B+ Trees require less disk space",
         "B+ Trees store data only in leaf nodes, allowing efficient range queries via linked leaves",
         "B+ Trees support faster insertions",
         "B+ Trees have lower tree height"
     ],
     "correct_answer": 1,
     "explanation": "In B+ Trees, all data is in leaf nodes which are linked together. This enables efficient sequential/range scans without traversing the tree again."},

    {"subject": "Database Management Systems", "topic": "SQL", "difficulty": "hard",
     "concept": "SQL Aggregation",
     "text": "What does the following query return?\nSELECT dept, COUNT(*) FROM employees GROUP BY dept HAVING COUNT(*) > 5;",
     "options": [
         "All departments with their employee count",
         "Departments where more than 5 employees exist",
         "Employees who belong to more than 5 departments",
         "Syntax error — HAVING cannot be used with COUNT"
     ],
     "correct_answer": 1,
     "explanation": "GROUP BY dept groups employees by department. COUNT(*) counts rows per group. HAVING COUNT(*) > 5 filters to only groups (departments) with more than 5 employees."},

    # ── Operating Systems ────────────────────────────────────────────────────
    {"subject": "Operating Systems", "topic": "CPU Scheduling", "difficulty": "easy",
     "concept": "Round Robin Scheduling",
     "text": "In Round Robin scheduling, what determines how long each process runs before being preempted?",
     "options": ["Priority value", "Burst time", "Time quantum (time slice)", "Arrival time"],
     "correct_answer": 2,
     "explanation": "Round Robin uses a fixed time quantum. Each process runs for the quantum, then is moved to the back of the ready queue, giving all processes equal CPU time."},

    {"subject": "Operating Systems", "topic": "Deadlock", "difficulty": "medium",
     "concept": "Deadlock Conditions",
     "text": "Which of the following is NOT one of the four necessary conditions for a deadlock?",
     "options": ["Mutual Exclusion", "Hold and Wait", "Preemption", "Circular Wait"],
     "correct_answer": 2,
     "explanation": "The four conditions for deadlock are: Mutual Exclusion, Hold and Wait, NO Preemption, and Circular Wait. Preemption (allowing forceful resource reallocation) actually PREVENTS deadlock."},

    {"subject": "Operating Systems", "topic": "Memory Management", "difficulty": "medium",
     "concept": "Page Replacement",
     "text": "Which page replacement algorithm replaces the page that will not be used for the longest time in the future?",
     "options": ["FIFO", "LRU (Least Recently Used)", "Optimal (OPT)", "Clock Algorithm"],
     "correct_answer": 2,
     "explanation": "Optimal (Bélády's) algorithm replaces the page not needed for the longest future time. It's theoretically optimal but impractical (requires future knowledge). Used as a benchmark."},

    {"subject": "Operating Systems", "topic": "Process vs Thread", "difficulty": "easy",
     "concept": "Process vs Thread",
     "text": "Which of the following is shared between threads of the same process?",
     "options": [
         "Program Counter",
         "Stack",
         "CPU Registers",
         "Heap Memory and Global Variables"
     ],
     "correct_answer": 3,
     "explanation": "Threads within a process share heap memory, global variables, and open file handles. Each thread has its OWN stack, program counter, and registers."},

    {"subject": "Operating Systems", "topic": "Synchronization", "difficulty": "hard",
     "concept": "Semaphore",
     "text": "A binary semaphore is initialized to 1. Two processes P1 and P2 both execute wait(S). What is the value of S after both execute wait()?",
     "options": ["2", "1", "0", "-1"],
     "correct_answer": 3,
     "explanation": "Binary semaphore starts at 1. P1 calls wait(): S becomes 0 (P1 enters critical section). P2 calls wait(): S becomes -1 (P2 blocks). Negative value indicates waiting processes."},

    # ── Computer Networks ────────────────────────────────────────────────────
    {"subject": "Computer Networks", "topic": "OSI Model", "difficulty": "easy",
     "concept": "OSI Layers",
     "text": "Which OSI layer is responsible for logical addressing (IP addresses) and routing?",
     "options": ["Data Link Layer (Layer 2)", "Network Layer (Layer 3)", "Transport Layer (Layer 4)", "Application Layer (Layer 7)"],
     "correct_answer": 1,
     "explanation": "The Network Layer (Layer 3) handles logical addressing (IP), routing, and forwarding packets between networks. Routers operate at this layer."},

    {"subject": "Computer Networks", "topic": "TCP/IP", "difficulty": "medium",
     "concept": "TCP vs UDP",
     "text": "Which of the following uses UDP instead of TCP?",
     "options": ["HTTP", "FTP", "DNS", "SMTP"],
     "correct_answer": 2,
     "explanation": "DNS uses UDP (port 53) for quick query-response lookups. The small packet size and tolerance for retry make UDP efficient for DNS. TCP is used only for large zone transfers."},

    {"subject": "Computer Networks", "topic": "TCP/IP", "difficulty": "hard",
     "concept": "TCP Three-Way Handshake",
     "text": "What is the correct sequence of a TCP three-way handshake?",
     "options": [
         "SYN → SYN-ACK → ACK",
         "ACK → SYN → SYN-ACK",
         "SYN → ACK → FIN",
         "SYN-ACK → SYN → ACK"
     ],
     "correct_answer": 0,
     "explanation": "TCP connection: Client sends SYN, Server replies SYN-ACK, Client confirms with ACK. This establishes a reliable connection before data transfer."},

    {"subject": "Computer Networks", "topic": "IP Addressing", "difficulty": "medium",
     "concept": "Subnetting",
     "text": "How many usable host addresses are available in a /28 subnet?",
     "options": ["16", "14", "30", "32"],
     "correct_answer": 1,
     "explanation": "/28 means 4 host bits. Total addresses = 2⁴ = 16. Subtract 2 (network + broadcast) = 14 usable hosts."},

    {"subject": "Computer Networks", "topic": "HTTP", "difficulty": "easy",
     "concept": "HTTP Status Codes",
     "text": "Which HTTP status code indicates that a requested resource was not found on the server?",
     "options": ["200", "301", "403", "404"],
     "correct_answer": 3,
     "explanation": "404 Not Found means the server cannot find the requested resource. 200=OK, 301=Moved Permanently, 403=Forbidden (found but no permission)."},

    # ── Python Programming ───────────────────────────────────────────────────
    {"subject": "Python Programming", "topic": "Data Types", "difficulty": "easy",
     "concept": "Mutable vs Immutable",
     "text": "Which of the following Python data types is MUTABLE?",
     "options": ["tuple", "str", "int", "list"],
     "correct_answer": 3,
     "explanation": "Lists are mutable — you can change their contents after creation. Tuples, strings, and integers are immutable — once created, they cannot be changed in place."},

    {"subject": "Python Programming", "topic": "Functions", "difficulty": "medium",
     "concept": "Decorators",
     "text": "What is the output of this Python code?\n\ndef dec(f):\n    def wrapper():\n        print('Before')\n        f()\n        print('After')\n    return wrapper\n\n@dec\ndef hello():\n    print('Hello')\n\nhello()",
     "options": [
         "Hello",
         "Before\nHello\nAfter",
         "Before\nAfter",
         "Compilation Error"
     ],
     "correct_answer": 1,
     "explanation": "@dec replaces hello with wrapper. Calling hello() calls wrapper() which prints 'Before', then calls original f() printing 'Hello', then prints 'After'."},

    {"subject": "Python Programming", "topic": "Comprehensions", "difficulty": "medium",
     "concept": "List Comprehension",
     "text": "What does this list comprehension produce?\n[x**2 for x in range(5) if x % 2 == 0]",
     "options": ["[0, 1, 4, 9, 16]", "[0, 4, 16]", "[1, 9]", "[0, 2, 4]"],
     "correct_answer": 1,
     "explanation": "range(5) gives 0,1,2,3,4. Filter: x%2==0 keeps 0,2,4. Then x**2: 0²=0, 2²=4, 4²=16. Result: [0, 4, 16]."},

    {"subject": "Python Programming", "topic": "Generators", "difficulty": "hard",
     "concept": "Generator Functions",
     "text": "What is the key difference between a regular function and a generator function in Python?",
     "options": [
         "Generators use return instead of yield",
         "Generators produce all values at once and store in memory",
         "Generators use yield to produce values lazily, one at a time",
         "Generators cannot take arguments"
     ],
     "correct_answer": 2,
     "explanation": "Generator functions use 'yield' to produce values one at a time (lazy evaluation), preserving function state between calls. This is memory-efficient for large data streams."},

    {"subject": "Python Programming", "topic": "OOP", "difficulty": "medium",
     "concept": "Class Methods",
     "text": "What is the difference between @classmethod and @staticmethod in Python?",
     "options": [
         "They are identical",
         "@classmethod receives 'cls' (class) as first argument; @staticmethod receives no implicit argument",
         "@staticmethod receives 'self'; @classmethod receives nothing",
         "@classmethod can only be called on instances"
     ],
     "correct_answer": 1,
     "explanation": "@classmethod gets 'cls' (the class itself) as first arg and can access/modify class state. @staticmethod gets no implicit argument — it's just a regular function in the class namespace."},

    # ── C Programming ────────────────────────────────────────────────────────
    {"subject": "C Programming", "topic": "Pointers", "difficulty": "medium",
     "concept": "Pointer Arithmetic",
     "text": "What is the output of this C code?\nint arr[] = {10, 20, 30};\nint *p = arr;\nprintf(\"%d\", *(p + 1));",
     "options": ["10", "20", "30", "Address of arr[1]"],
     "correct_answer": 1,
     "explanation": "p points to arr[0]. p+1 moves the pointer by sizeof(int) bytes to arr[1]. *(p+1) dereferences to get value at arr[1] = 20."},

    {"subject": "C Programming", "topic": "Memory", "difficulty": "medium",
     "concept": "Dynamic Memory Allocation",
     "text": "What is a memory leak in C?",
     "options": [
         "Accessing memory out of bounds",
         "Using a pointer after freeing it",
         "Allocating memory with malloc but never freeing it",
         "Declaring too many local variables"
     ],
     "correct_answer": 2,
     "explanation": "A memory leak occurs when dynamically allocated memory (malloc/calloc) is never freed with free(), causing the program to consume increasing memory over time."},

    {"subject": "C Programming", "topic": "Pointers", "difficulty": "hard",
     "concept": "Dangling Pointer",
     "text": "What is a dangling pointer?",
     "options": [
         "A pointer that points to NULL",
         "A pointer to a valid memory location",
         "A pointer that points to memory that has been freed or is out of scope",
         "A pointer to a global variable"
     ],
     "correct_answer": 2,
     "explanation": "A dangling pointer points to memory that's been freed (via free()) or has gone out of scope. Dereferencing it causes undefined behavior. Fix: set pointer to NULL after free()."},

    {"subject": "C Programming", "topic": "Strings", "difficulty": "medium",
     "concept": "String Functions",
     "text": "What does the strlen() function return in C?",
     "options": [
         "Size of the string including null terminator",
         "Number of characters excluding the null terminator",
         "Memory address of the string",
         "Number of words in the string"
     ],
     "correct_answer": 1,
     "explanation": "strlen() returns the number of characters in the string NOT including the null terminator '\\0'. Use sizeof() to get the full array size including '\\0'."},

    # ── Web Development ──────────────────────────────────────────────────────
    {"subject": "Web Development", "topic": "JavaScript", "difficulty": "medium",
     "concept": "Event Loop",
     "text": "What is the output of this JavaScript code?\nconsole.log('1');\nsetTimeout(() => console.log('2'), 0);\nconsole.log('3');",
     "options": ["1, 2, 3", "1, 3, 2", "2, 1, 3", "3, 2, 1"],
     "correct_answer": 1,
     "explanation": "JavaScript is single-threaded. setTimeout callback goes to the callback queue. Synchronous code runs first: '1', '3'. Then event loop processes setTimeout: '2'. Output: 1, 3, 2."},

    {"subject": "Web Development", "topic": "CSS", "difficulty": "easy",
     "concept": "CSS Specificity",
     "text": "Which CSS selector has the highest specificity?",
     "options": ["p", ".class", "#id", "* (universal)"],
     "correct_answer": 2,
     "explanation": "Specificity order (highest to lowest): inline styles > #id > .class/attribute/pseudo-class > element/pseudo-element > * (universal). ID selectors have specificity of 0,1,0,0 vs class at 0,0,1,0."},

    {"subject": "Web Development", "topic": "HTTP", "difficulty": "medium",
     "concept": "REST Methods",
     "text": "Which HTTP method is idempotent and used to completely replace an existing resource?",
     "options": ["POST", "PATCH", "PUT", "DELETE"],
     "correct_answer": 2,
     "explanation": "PUT is idempotent (calling it multiple times produces same result) and replaces the entire resource. PATCH partially updates. POST creates (not idempotent). DELETE removes."},

    # ── Software Engineering ─────────────────────────────────────────────────
    {"subject": "Software Engineering", "topic": "SDLC", "difficulty": "easy",
     "concept": "Agile",
     "text": "In Agile/Scrum, what is a 'Sprint'?",
     "options": [
         "A long-term project phase lasting 6-12 months",
         "A short, time-boxed iteration (typically 1-4 weeks) to complete a set of features",
         "A daily standup meeting",
         "A code review session"
     ],
     "correct_answer": 1,
     "explanation": "A Sprint is a fixed-length iteration in Scrum (usually 1-4 weeks) during which a shippable product increment is created from the Sprint Backlog items."},

    {"subject": "Software Engineering", "topic": "Design Patterns", "difficulty": "medium",
     "concept": "SOLID Principles",
     "text": "The 'O' in SOLID stands for the Open/Closed Principle. What does it mean?",
     "options": [
         "Classes should be open to modification only",
         "Software entities should be open for extension but closed for modification",
         "Only one class should be open at a time",
         "Code should be open source"
     ],
     "correct_answer": 1,
     "explanation": "Open/Closed Principle: software entities (classes, functions) should be open for extension (add new behavior) but closed for modification (don't change existing code). Achieved via inheritance and interfaces."},

    # ── Discrete Mathematics ─────────────────────────────────────────────────
    {"subject": "Discrete Mathematics", "topic": "Graph Theory", "difficulty": "medium",
     "concept": "Euler Path",
     "text": "A graph has an Euler Path (visiting every edge exactly once) if and only if:",
     "options": [
         "All vertices have even degree",
         "Exactly 0 or 2 vertices have odd degree",
         "All vertices have odd degree",
         "The graph is a complete graph"
     ],
     "correct_answer": 1,
     "explanation": "Euler Path exists if exactly 0 vertices have odd degree (Euler Circuit) or exactly 2 vertices have odd degree (path starts and ends at those). Euler's theorem by Königsberg bridge problem."},

    {"subject": "Discrete Mathematics", "topic": "Logic", "difficulty": "easy",
     "concept": "Boolean Logic",
     "text": "What is the result of: NOT(A AND NOT(B)) when A=true, B=false?",
     "options": ["true", "false", "undefined", "A XOR B"],
     "correct_answer": 1,
     "explanation": "NOT(B)=true, A AND true=true, NOT(true)=false. Step by step: NOT(true AND NOT(false))=NOT(true AND true)=NOT(true)=false."},

    # ── Computer Organization ────────────────────────────────────────────────
    {"subject": "Computer Organization", "topic": "Cache", "difficulty": "medium",
     "concept": "Cache Memory",
     "text": "What is 'cache miss' in computer architecture?",
     "options": [
         "When the CPU finds the required data in the cache",
         "When the CPU cannot find the required data in the cache and must fetch from RAM",
         "When the cache memory is full",
         "When data in cache is corrupted"
     ],
     "correct_answer": 1,
     "explanation": "A cache miss occurs when the CPU looks for data in cache (fast) but doesn't find it, requiring a fetch from main memory (RAM, much slower). Cache hit = found in cache."},

    {"subject": "Computer Organization", "topic": "Pipelining", "difficulty": "medium",
     "concept": "Pipeline Hazards",
     "text": "Which type of pipeline hazard occurs when an instruction depends on the result of a previous instruction that hasn't completed yet?",
     "options": ["Structural Hazard", "Data Hazard", "Control Hazard", "Memory Hazard"],
     "correct_answer": 1,
     "explanation": "Data Hazard (RAW — Read After Write): instruction 2 needs a value that instruction 1 hasn't finished computing. Solutions: forwarding, stalling (NOPs)."},

    # ── Java Programming ─────────────────────────────────────────────────────
    {"subject": "Java Programming", "topic": "Collections", "difficulty": "medium",
     "concept": "ArrayList vs LinkedList",
     "text": "In Java, which Collection is preferred when frequent insertions/deletions at the middle are required?",
     "options": ["ArrayList", "LinkedList", "HashMap", "TreeSet"],
     "correct_answer": 1,
     "explanation": "LinkedList has O(1) insertion/deletion once the position is known (no shifting needed). ArrayList requires O(n) shifting. However, LinkedList has O(n) random access vs ArrayList's O(1)."},

    {"subject": "Java Programming", "topic": "Multithreading", "difficulty": "hard",
     "concept": "Synchronized",
     "text": "What does the 'synchronized' keyword do in Java?",
     "options": [
         "Speeds up execution by running methods in parallel",
         "Ensures only one thread executes the synchronized method/block at a time",
         "Copies variables to each thread's local memory",
         "Prevents garbage collection of the object"
     ],
     "correct_answer": 1,
     "explanation": "synchronized acquires the object's intrinsic lock before executing. Only one thread holds this lock at a time, preventing race conditions in critical sections."},

    {"subject": "Java Programming", "topic": "OOP", "difficulty": "medium",
     "concept": "Java final keyword",
     "text": "What does 'final' mean when applied to a variable, method, and class respectively in Java?",
     "options": [
         "All become static",
         "Variable=constant, Method=cannot override, Class=cannot extend",
         "Variable=volatile, Method=abstract, Class=singleton",
         "Variable=global, Method=static, Class=abstract"
     ],
     "correct_answer": 1,
     "explanation": "final variable: value cannot change after init (constant). final method: subclasses cannot override it. final class: cannot be subclassed (e.g., String class is final)."},
]


def seed():
    # Build subject name → id map
    subj_map = {}
    rows = execute("SELECT id, name FROM subjects", ())
    for r in rows:
        subj_map[r["name"]] = r["id"]

    inserted = 0
    skipped = 0
    for q in QUESTIONS:
        subj_name = q["subject"]
        subj_id = subj_map.get(subj_name)
        if not subj_id:
            print(f"  SKIP (no subject): {subj_name}")
            skipped += 1
            continue

        # Check for duplicate
        existing = execute_one(
            "SELECT id FROM question_bank WHERE subject_id=%s AND text=%s",
            (subj_id, q["text"]),
        )
        if existing:
            skipped += 1
            continue

        execute_one(
            """INSERT INTO question_bank
               (subject_id, topic, text, options, correct_answer, explanation, concept, difficulty)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
            (subj_id, q["topic"], q["text"], json.dumps(q["options"]),
             q["correct_answer"], q.get("explanation",""), q.get("concept",""), q["difficulty"]),
        )
        inserted += 1

    print(f"Seeded {inserted} questions, skipped {skipped}.")


if __name__ == "__main__":
    seed()
