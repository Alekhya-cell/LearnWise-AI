import { useState } from "react";
import { useQuizzes, useGenerateQuiz } from "@/hooks/useQuizzes";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import type { Subject } from "@/lib/types";
import { Sparkles, ClipboardList, Clock, BookOpen, ChevronRight, AlertTriangle, ExternalLink, Lightbulb } from "lucide-react";
import { Link } from "wouter";
import { useToast } from "@/hooks/use-toast";

const TOPIC_SUGGESTIONS: Record<string, string[]> = {
  "Data Structures & Algorithms": ["Arrays & Strings", "Linked Lists", "Stacks & Queues", "Binary Trees", "Graph Traversal", "Dynamic Programming", "Sorting Algorithms", "Hashing"],
  "Object-Oriented Programming": ["Classes & Objects", "Inheritance", "Polymorphism", "Encapsulation", "Abstraction", "Design Patterns", "SOLID Principles"],
  "Database Management Systems": ["SQL Queries", "Normalization", "Transactions & ACID", "Indexing", "ER Diagrams", "Joins", "NoSQL vs SQL"],
  "Operating Systems": ["Process Scheduling", "Memory Management", "Deadlocks", "File Systems", "Virtual Memory", "Semaphores & Mutex", "CPU Scheduling Algorithms"],
  "Computer Networks": ["OSI Model", "TCP/IP Protocol", "HTTP & HTTPS", "DNS & DHCP", "Routing Algorithms", "Network Security", "Socket Programming"],
  "C Programming": ["Pointers & Memory", "Structs & Unions", "File I/O", "Dynamic Memory Allocation", "Preprocessors & Macros", "Bitwise Operations"],
  "Python Programming": ["Lists & Dictionaries", "OOP in Python", "Decorators & Generators", "File Handling", "Exception Handling", "NumPy & Pandas", "Async Programming"],
  "Java Programming": ["Collections Framework", "Multithreading", "Exception Handling", "JVM Internals", "Generics", "Streams & Lambda", "Spring Framework"],
  "Web Development": ["HTML & CSS Basics", "JavaScript DOM", "React Hooks", "REST APIs", "HTTP Methods", "Authentication & JWT", "CSS Flexbox & Grid"],
  "Software Engineering": ["SDLC Models", "Agile & Scrum", "Design Patterns", "Unit Testing", "Git Workflows", "System Design", "Code Review"],
  "Discrete Mathematics": ["Propositional Logic", "Set Theory", "Graph Theory", "Combinatorics", "Mathematical Induction", "Boolean Algebra"],
  "Computer Organization": ["CPU Architecture", "Memory Hierarchy", "Assembly Language", "Pipelining", "Cache Memory", "Instruction Set Architecture"],
};

const CS_SUBJECTS = new Set(Object.keys(TOPIC_SUGGESTIONS));

function difficultyColor(d: string) {
  if (d === "hard") return "destructive";
  if (d === "medium") return "secondary";
  return "outline";
}

export default function QuizzesPage() {
  const { data: quizzes = [], isLoading } = useQuizzes();
  const { data: subjects = [] } = useQuery<Subject[]>({
    queryKey: ["subjects"],
    queryFn: () => apiGet<Subject[]>("/api/subjects"),
  });
  const generateQuiz = useGenerateQuiz();
  const { toast } = useToast();

  const [genOpen, setGenOpen] = useState(false);
  const [quotaError, setQuotaError] = useState(false);
  const [genForm, setGenForm] = useState({
    subjectId: "",
    topic: "",
    difficulty: "medium",
    questionCount: 10,
    focusOnGaps: true,
  });

  const selectedSubject = subjects.find(s => String(s.id) === genForm.subjectId);
  const suggestions = selectedSubject ? TOPIC_SUGGESTIONS[selectedSubject.name] ?? [] : [];
  const isCS = selectedSubject ? CS_SUBJECTS.has(selectedSubject.name) : false;

  const csSubjects = subjects.filter(s => CS_SUBJECTS.has(s.name));
  const otherSubjects = subjects.filter(s => !CS_SUBJECTS.has(s.name));

  const handleGenerate = async () => {
    if (!genForm.subjectId || !genForm.topic) {
      toast({ title: "Please fill in all fields", variant: "destructive" });
      return;
    }
    setQuotaError(false);
    try {
      const quiz = await generateQuiz.mutateAsync({
        subjectId: Number(genForm.subjectId),
        topic: genForm.topic,
        difficulty: genForm.difficulty,
        questionCount: genForm.questionCount,
        focusOnGaps: genForm.focusOnGaps,
      });
      setGenOpen(false);
      setGenForm(f => ({ ...f, topic: "" }));
      toast({ title: "Quiz generated!", description: `"${quiz.title}" is ready to take.` });
    } catch (e: any) {
      const msg: string = e?.message ?? "";
      if (msg.includes("quota") || msg.includes("402") || msg.includes("billing")) {
        setQuotaError(true);
      } else {
        toast({ title: "Failed to generate quiz", description: msg || "Unknown error", variant: "destructive" });
      }
    }
  };

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-5xl">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Quizzes</h1>
          <p className="text-muted-foreground text-sm mt-1">AI-generated quizzes — general & B.Tech CS level</p>
        </div>
        <Dialog open={genOpen} onOpenChange={v => { setGenOpen(v); if (!v) setQuotaError(false); }}>
          <DialogTrigger asChild>
            <Button className="gap-2">
              <Sparkles className="h-4 w-4" /> Generate AI Quiz
            </Button>
          </DialogTrigger>
          <DialogContent className="max-w-lg">
            <DialogHeader>
              <DialogTitle className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-primary" /> Generate AI Quiz
              </DialogTitle>
            </DialogHeader>

            {quotaError && (
              <Alert variant="destructive" className="mt-2">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription className="space-y-2">
                  <p className="font-semibold">OpenAI API quota exceeded</p>
                  <p className="text-sm">Your OpenAI account has run out of credits. To fix this:</p>
                  <ol className="text-sm list-decimal ml-4 space-y-1">
                    <li>Go to <a href="https://platform.openai.com/account/billing" target="_blank" rel="noreferrer" className="underline font-medium inline-flex items-center gap-1">platform.openai.com/billing <ExternalLink className="h-3 w-3" /></a></li>
                    <li>Add a payment method and buy credits</li>
                    <li>Update your <code className="bg-destructive/20 px-1 rounded">OPENAI_API_KEY</code> secret in Replit if needed</li>
                  </ol>
                </AlertDescription>
              </Alert>
            )}

            <div className="space-y-4 mt-2">
              <div>
                <Label>Subject</Label>
                <Select value={genForm.subjectId} onValueChange={v => setGenForm(f => ({ ...f, subjectId: v, topic: "" }))}>
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select subject..." />
                  </SelectTrigger>
                  <SelectContent>
                    {csSubjects.length > 0 && (
                      <>
                        <div className="px-2 py-1.5 text-xs font-semibold text-muted-foreground uppercase tracking-wide">
                          💻 B.Tech / CS
                        </div>
                        {csSubjects.map(s => (
                          <SelectItem key={s.id} value={String(s.id)}>{s.name}</SelectItem>
                        ))}
                      </>
                    )}
                    {otherSubjects.length > 0 && (
                      <>
                        <div className="px-2 py-1.5 text-xs font-semibold text-muted-foreground uppercase tracking-wide mt-1">
                          📚 General
                        </div>
                        {otherSubjects.map(s => (
                          <SelectItem key={s.id} value={String(s.id)}>{s.name}</SelectItem>
                        ))}
                      </>
                    )}
                  </SelectContent>
                </Select>
                {isCS && (
                  <p className="text-xs text-primary mt-1 flex items-center gap-1">
                    <Sparkles className="h-3 w-3" /> B.Tech level — includes code-output questions
                  </p>
                )}
              </div>

              <div>
                <Label>Topic</Label>
                <Input
                  className="mt-1"
                  placeholder={isCS ? "e.g. Binary Trees, Pointers, SQL Joins..." : "e.g. Quadratic equations, World War II..."}
                  value={genForm.topic}
                  onChange={e => setGenForm(f => ({ ...f, topic: e.target.value }))}
                />
                {suggestions.length > 0 && (
                  <div className="mt-2">
                    <p className="text-xs text-muted-foreground flex items-center gap-1 mb-1.5">
                      <Lightbulb className="h-3 w-3" /> Quick pick:
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {suggestions.map(s => (
                        <button
                          key={s}
                          onClick={() => setGenForm(f => ({ ...f, topic: s }))}
                          className="px-2 py-0.5 rounded-full border text-xs hover:bg-primary hover:text-primary-foreground hover:border-primary transition-colors"
                        >
                          {s}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label>Difficulty</Label>
                  <Select value={genForm.difficulty} onValueChange={v => setGenForm(f => ({ ...f, difficulty: v }))}>
                    <SelectTrigger className="mt-1"><SelectValue /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="easy">Easy</SelectItem>
                      <SelectItem value="medium">Medium</SelectItem>
                      <SelectItem value="hard">Hard</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label>Questions</Label>
                  <Select
                    value={String(genForm.questionCount)}
                    onValueChange={v => setGenForm(f => ({ ...f, questionCount: Number(v) }))}
                  >
                    <SelectTrigger className="mt-1"><SelectValue /></SelectTrigger>
                    <SelectContent>
                      {[5, 10, 15, 20].map(n => (
                        <SelectItem key={n} value={String(n)}>{n} questions</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="focusGaps"
                  checked={genForm.focusOnGaps}
                  onChange={e => setGenForm(f => ({ ...f, focusOnGaps: e.target.checked }))}
                  className="rounded"
                />
                <Label htmlFor="focusGaps" className="text-sm cursor-pointer">
                  Focus on my learning gaps
                </Label>
              </div>

              <Button
                className="w-full gap-2"
                onClick={handleGenerate}
                disabled={generateQuiz.isPending}
              >
                {generateQuiz.isPending ? (
                  <><div className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> Generating with AI...</>
                ) : (
                  <><Sparkles className="h-4 w-4" /> Generate Quiz</>
                )}
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      {isLoading ? (
        <div className="grid md:grid-cols-2 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-36 bg-muted animate-pulse rounded-xl" />
          ))}
        </div>
      ) : quizzes.length === 0 ? (
        <Card className="text-center py-16">
          <CardContent>
            <ClipboardList className="h-12 w-12 mx-auto mb-4 text-muted-foreground/40" />
            <h3 className="font-semibold text-lg">No quizzes yet</h3>
            <p className="text-muted-foreground text-sm mt-1 mb-4">Generate your first AI quiz to get started</p>
            <Button onClick={() => setGenOpen(true)} className="gap-2">
              <Sparkles className="h-4 w-4" /> Generate Quiz
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid md:grid-cols-2 gap-4">
          {quizzes.map(quiz => (
            <Card key={quiz.id} className="hover:shadow-md transition-shadow">
              <CardHeader className="pb-2">
                <div className="flex items-start justify-between gap-2">
                  <CardTitle className="text-base line-clamp-2">{quiz.title}</CardTitle>
                  {quiz.isAiGenerated && (
                    <Badge variant="secondary" className="gap-1 flex-shrink-0 text-xs">
                      <Sparkles className="h-3 w-3" /> AI
                    </Badge>
                  )}
                </div>
                <CardDescription className="flex items-center gap-2 flex-wrap mt-1">
                  <span className="flex items-center gap-1">
                    <BookOpen className="h-3 w-3" /> {quiz.subjectName}
                  </span>
                  <span className="flex items-center gap-1">
                    <ClipboardList className="h-3 w-3" /> {quiz.questionCount} questions
                  </span>
                  {quiz.timeLimit && (
                    <span className="flex items-center gap-1">
                      <Clock className="h-3 w-3" /> {quiz.timeLimit}min
                    </span>
                  )}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <Badge variant={difficultyColor(quiz.difficulty) as any} className="capitalize text-xs">
                    {quiz.difficulty}
                  </Badge>
                  <Link href={`/quiz/${quiz.id}`}>
                    <Button size="sm" className="gap-1">
                      Start <ChevronRight className="h-4 w-4" />
                    </Button>
                  </Link>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
