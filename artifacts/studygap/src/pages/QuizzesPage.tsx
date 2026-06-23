import { useState } from "react";
import { useQuizzes, useGenerateQuiz, useQuizResults } from "@/hooks/useQuizzes";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import type { Subject } from "@/lib/types";
import { Sparkles, ClipboardList, Clock, BookOpen, Plus, ChevronRight } from "lucide-react";
import { Link } from "wouter";
import { useToast } from "@/hooks/use-toast";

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
  const [genForm, setGenForm] = useState({
    subjectId: "",
    topic: "",
    difficulty: "medium",
    questionCount: 10,
    focusOnGaps: true,
  });

  const handleGenerate = async () => {
    if (!genForm.subjectId || !genForm.topic) {
      toast({ title: "Please fill in all fields", variant: "destructive" });
      return;
    }
    try {
      const quiz = await generateQuiz.mutateAsync({
        subjectId: Number(genForm.subjectId),
        topic: genForm.topic,
        difficulty: genForm.difficulty,
        questionCount: genForm.questionCount,
        focusOnGaps: genForm.focusOnGaps,
      });
      setGenOpen(false);
      toast({ title: "Quiz generated!", description: `"${quiz.title}" is ready to take.` });
    } catch (e: any) {
      toast({ title: "Failed to generate quiz", description: e.message, variant: "destructive" });
    }
  };

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-5xl">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Quizzes</h1>
          <p className="text-muted-foreground text-sm mt-1">Take quizzes to test your knowledge</p>
        </div>
        <Dialog open={genOpen} onOpenChange={setGenOpen}>
          <DialogTrigger asChild>
            <Button className="gap-2">
              <Sparkles className="h-4 w-4" /> Generate AI Quiz
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-primary" /> Generate AI Quiz
              </DialogTitle>
            </DialogHeader>
            <div className="space-y-4 mt-2">
              <div>
                <Label>Subject</Label>
                <Select value={genForm.subjectId} onValueChange={v => setGenForm(f => ({ ...f, subjectId: v }))}>
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select subject..." />
                  </SelectTrigger>
                  <SelectContent>
                    {subjects.map(s => (
                      <SelectItem key={s.id} value={String(s.id)}>{s.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label>Topic</Label>
                <Input
                  className="mt-1"
                  placeholder="e.g. Quadratic equations, World War II..."
                  value={genForm.topic}
                  onChange={e => setGenForm(f => ({ ...f, topic: e.target.value }))}
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label>Difficulty</Label>
                  <Select value={genForm.difficulty} onValueChange={v => setGenForm(f => ({ ...f, difficulty: v }))}>
                    <SelectTrigger className="mt-1">
                      <SelectValue />
                    </SelectTrigger>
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
                  <><div className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> Generating...</>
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
