import { useState, useEffect, useRef } from "react";
import { useParams, useLocation } from "wouter";
import { useQuiz, useSubmitQuiz } from "@/hooks/useQuizzes";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { CheckCircle2, XCircle, Clock, ChevronLeft, ChevronRight, Brain } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { cn } from "@/lib/utils";

export default function QuizTakePage() {
  const { id } = useParams<{ id: string }>();
  const [, navigate] = useLocation();
  const { data: quiz, isLoading } = useQuiz(Number(id));
  const submitQuiz = useSubmitQuiz();
  const { toast } = useToast();

  const [current, setCurrent] = useState(0);
  const [answers, setAnswers] = useState<(number | null)[]>([]);
  const [submitted, setSubmitted] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [seconds, setSeconds] = useState(0);
  const timerRef = useRef<NodeJS.Timeout>();

  useEffect(() => {
    if (!submitted) {
      timerRef.current = setInterval(() => setSeconds(s => s + 1), 1000);
    }
    return () => clearInterval(timerRef.current);
  }, [submitted]);

  useEffect(() => {
    if (quiz) {
      setAnswers(new Array(quiz.questions?.length || 0).fill(null));
    }
  }, [quiz]);

  if (isLoading) {
    return (
      <div className="p-6 space-y-4 max-w-2xl mx-auto">
        <div className="h-8 bg-muted animate-pulse rounded" />
        <div className="h-64 bg-muted animate-pulse rounded-xl" />
      </div>
    );
  }

  if (!quiz || !quiz.questions) return null;

  const questions = quiz.questions;
  const formatTime = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;

  const handleSelect = (optionIdx: number) => {
    if (submitted) return;
    setAnswers(prev => {
      const next = [...prev];
      next[current] = optionIdx;
      return next;
    });
  };

  const handleSubmit = async () => {
    clearInterval(timerRef.current);
    const finalAnswers = answers.map(a => a ?? -1);
    try {
      const res = await submitQuiz.mutateAsync({
        quizId: Number(id),
        answers: finalAnswers,
        timeTaken: seconds,
      });
      setResult(res);
      setSubmitted(true);
    } catch (e: any) {
      toast({ title: "Submission failed", description: e.message, variant: "destructive" });
    }
  };

  const answeredCount = answers.filter(a => a !== null).length;

  if (submitted && result) {
    const pct = Math.round(result.score);
    const passed = pct >= 70;
    return (
      <div className="p-4 md:p-6 max-w-2xl mx-auto space-y-6">
        <div className="text-center py-6">
          <div className={`inline-flex items-center justify-center w-20 h-20 rounded-full mb-4 ${
            passed ? "bg-green-100 text-green-600 dark:bg-green-900/30" : "bg-red-100 text-red-600 dark:bg-red-900/30"
          }`}>
            {passed ? <CheckCircle2 className="h-10 w-10" /> : <XCircle className="h-10 w-10" />}
          </div>
          <h1 className="text-3xl font-bold">{pct}%</h1>
          <p className="text-muted-foreground mt-1">{result.correctAnswers} / {result.totalQuestions} correct</p>
          <div className="flex items-center justify-center gap-2 mt-2">
            <Clock className="h-4 w-4 text-muted-foreground" />
            <span className="text-sm text-muted-foreground">{formatTime(seconds)}</span>
          </div>
        </div>

        {result.aiAnalysis && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm flex items-center gap-2">
                <Brain className="h-4 w-4 text-primary" /> AI Analysis
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground leading-relaxed">{result.aiAnalysis}</p>
            </CardContent>
          </Card>
        )}

        {result.weakConcepts?.length > 0 && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Concepts to Review</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-2">
              {result.weakConcepts.map((c: string, i: number) => (
                <Badge key={i} variant="secondary">{c}</Badge>
              ))}
            </CardContent>
          </Card>
        )}

        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm">Question Review</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            {questions.map((q, qi) => {
              const ans = answers[qi];
              const correct = q.correctAnswer;
              const isCorrect = ans === correct;
              return (
                <div key={q.id} className="border-b border-border pb-4 last:border-0 last:pb-0">
                  <div className="flex items-start gap-2">
                    {isCorrect
                      ? <CheckCircle2 className="h-4 w-4 text-green-500 mt-0.5 flex-shrink-0" />
                      : <XCircle className="h-4 w-4 text-red-500 mt-0.5 flex-shrink-0" />}
                    <p className="text-sm font-medium">{q.text}</p>
                  </div>
                  <div className="mt-2 ml-6 space-y-1">
                    {q.options.map((opt, oi) => (
                      <div key={oi} className={cn(
                        "text-xs px-2 py-1 rounded",
                        oi === correct && "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300",
                        oi === ans && oi !== correct && "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300",
                      )}>
                        {opt}
                      </div>
                    ))}
                  </div>
                  {q.explanation && (
                    <p className="text-xs text-muted-foreground mt-1 ml-6">{q.explanation}</p>
                  )}
                </div>
              );
            })}
          </CardContent>
        </Card>

        <div className="flex gap-3">
          <Button variant="outline" onClick={() => navigate("/quizzes")} className="flex-1">
            Back to Quizzes
          </Button>
          <Button onClick={() => navigate("/gaps")} className="flex-1 gap-2">
            <Brain className="h-4 w-4" /> View My Gaps
          </Button>
        </div>
      </div>
    );
  }

  const q = questions[current];

  return (
    <div className="p-4 md:p-6 max-w-2xl mx-auto space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-bold text-lg">{quiz.title}</h1>
          <p className="text-muted-foreground text-sm">{quiz.subjectName}</p>
        </div>
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <Clock className="h-4 w-4" />
          {formatTime(seconds)}
        </div>
      </div>

      {/* Progress */}
      <div className="space-y-1">
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>Question {current + 1} of {questions.length}</span>
          <span>{answeredCount} answered</span>
        </div>
        <Progress value={(current + 1) / questions.length * 100} className="h-2" />
      </div>

      {/* Question */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base leading-relaxed">{q.text}</CardTitle>
          {q.concept && <Badge variant="outline" className="text-xs w-fit">{q.concept}</Badge>}
        </CardHeader>
        <CardContent className="space-y-3">
          {q.options.map((opt, oi) => (
            <button
              key={oi}
              onClick={() => handleSelect(oi)}
              className={cn(
                "w-full text-left px-4 py-3 rounded-lg border-2 text-sm transition-all",
                answers[current] === oi
                  ? "border-primary bg-primary/10 font-medium"
                  : "border-border hover:border-primary/50 hover:bg-muted/50"
              )}
            >
              <span className="font-mono text-xs mr-3 text-muted-foreground">
                {String.fromCharCode(65 + oi)}.
              </span>
              {opt}
            </button>
          ))}
        </CardContent>
      </Card>

      {/* Navigation */}
      <div className="flex items-center justify-between gap-3">
        <Button
          variant="outline"
          onClick={() => setCurrent(c => c - 1)}
          disabled={current === 0}
          className="gap-1"
        >
          <ChevronLeft className="h-4 w-4" /> Prev
        </Button>

        {current < questions.length - 1 ? (
          <Button onClick={() => setCurrent(c => c + 1)} className="gap-1">
            Next <ChevronRight className="h-4 w-4" />
          </Button>
        ) : (
          <Button
            onClick={handleSubmit}
            disabled={submitQuiz.isPending}
            className="gap-2 bg-green-600 hover:bg-green-700"
          >
            {submitQuiz.isPending
              ? <><div className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> Submitting...</>
              : <><CheckCircle2 className="h-4 w-4" /> Submit Quiz</>}
          </Button>
        )}
      </div>

      {/* Question dots */}
      <div className="flex flex-wrap gap-1.5 justify-center">
        {questions.map((_, qi) => (
          <button
            key={qi}
            onClick={() => setCurrent(qi)}
            className={cn(
              "h-6 w-6 rounded-full text-xs font-medium transition-colors",
              qi === current ? "bg-primary text-white"
                : answers[qi] !== null ? "bg-green-500 text-white"
                : "bg-muted text-muted-foreground hover:bg-muted/80"
            )}
          >
            {qi + 1}
          </button>
        ))}
      </div>
    </div>
  );
}
