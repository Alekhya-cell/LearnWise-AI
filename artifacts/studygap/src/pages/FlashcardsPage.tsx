import { useState } from "react";
import { useDecks, useDueCards, useGenerateDeck, useReviewCard, useDeleteDeck } from "@/hooks/useFlashcards";
import type { FlashcardDeck, Flashcard } from "@/hooks/useFlashcards";
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import type { Subject } from "@/lib/types";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Progress } from "@/components/ui/progress";
import {
  Layers, Sparkles, PlayCircle, RotateCcw, ChevronRight, CheckCircle2,
  XCircle, Clock, Brain, Trash2, AlertCircle
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useToast } from "@/hooks/use-toast";
import { format } from "date-fns";

/* ─── Study session component ──────────────────────────────────── */
function StudySession({
  deck,
  cards,
  onFinish,
}: {
  deck: FlashcardDeck;
  cards: Flashcard[];
  onFinish: () => void;
}) {
  const reviewCard = useReviewCard();
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [done, setDone] = useState<{ card: Flashcard; quality: number }[]>([]);
  const [sessionOver, setSessionOver] = useState(false);

  if (cards.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-16 gap-4">
        <CheckCircle2 className="h-14 w-14 text-green-500" />
        <h2 className="text-xl font-bold">No cards due!</h2>
        <p className="text-muted-foreground text-sm">All cards in this deck are up to date.</p>
        <Button onClick={onFinish} variant="outline">Back to Decks</Button>
      </div>
    );
  }

  if (sessionOver) {
    const avg = done.reduce((a, b) => a + b.quality, 0) / done.length;
    const correct = done.filter(d => d.quality >= 3).length;
    return (
      <div className="flex flex-col items-center justify-center py-8 gap-6 max-w-sm mx-auto text-center">
        <div className="p-5 rounded-full bg-primary/10">
          <Brain className="h-12 w-12 text-primary" />
        </div>
        <div>
          <h2 className="text-2xl font-bold">Session Complete!</h2>
          <p className="text-muted-foreground mt-1">{deck.name}</p>
        </div>
        <div className="grid grid-cols-3 gap-4 w-full">
          <div className="bg-card border border-border rounded-xl p-3">
            <p className="text-2xl font-bold">{done.length}</p>
            <p className="text-xs text-muted-foreground">Reviewed</p>
          </div>
          <div className="bg-green-50 dark:bg-green-900/20 rounded-xl p-3">
            <p className="text-2xl font-bold text-green-700 dark:text-green-400">{correct}</p>
            <p className="text-xs text-muted-foreground">Correct</p>
          </div>
          <div className="bg-red-50 dark:bg-red-900/20 rounded-xl p-3">
            <p className="text-2xl font-bold text-red-700 dark:text-red-400">{done.length - correct}</p>
            <p className="text-xs text-muted-foreground">Missed</p>
          </div>
        </div>
        <div className="w-full space-y-1">
          <div className="flex justify-between text-xs text-muted-foreground">
            <span>Retention rate</span>
            <span>{Math.round((correct / done.length) * 100)}%</span>
          </div>
          <Progress value={(correct / done.length) * 100} className="h-2" />
        </div>
        <Button onClick={onFinish} className="w-full">Back to Decks</Button>
      </div>
    );
  }

  const current = cards[index];

  const handleRate = async (quality: number) => {
    try {
      await reviewCard.mutateAsync({ cardId: current.id, quality });
    } catch {}
    setDone(prev => [...prev, { card: current, quality }]);
    if (index + 1 >= cards.length) {
      setSessionOver(true);
    } else {
      setIndex(i => i + 1);
      setFlipped(false);
    }
  };

  const diffColor = current.difficulty === "hard"
    ? "text-red-500" : current.difficulty === "easy"
    ? "text-green-500" : "text-yellow-500";

  return (
    <div className="max-w-xl mx-auto space-y-5">
      {/* Progress bar */}
      <div className="space-y-1">
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>{index + 1} / {cards.length}</span>
          <span>{Math.round((index / cards.length) * 100)}% done</span>
        </div>
        <Progress value={(index / cards.length) * 100} className="h-1.5" />
      </div>

      {/* Flashcard */}
      <div
        className="relative min-h-[280px] cursor-pointer select-none"
        onClick={() => setFlipped(f => !f)}
      >
        <Card className={cn(
          "min-h-[280px] flex flex-col justify-between transition-all duration-200",
          flipped ? "bg-primary/5 border-primary/30" : "hover:border-primary/40"
        )}>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                {current.concept && (
                  <Badge variant="outline" className="text-xs">{current.concept}</Badge>
                )}
                <span className={cn("text-xs font-medium capitalize", diffColor)}>
                  {current.difficulty}
                </span>
              </div>
              <span className="text-xs text-muted-foreground">
                {flipped ? "Answer" : "Tap to reveal"}
              </span>
            </div>
          </CardHeader>
          <CardContent className="flex-1 flex items-center justify-center">
            <p className={cn(
              "text-center text-lg leading-relaxed font-medium",
              flipped ? "text-foreground" : "text-foreground"
            )}>
              {flipped ? current.back : current.front}
            </p>
          </CardContent>
          <div className="px-6 pb-4 text-center">
            {!flipped && (
              <p className="text-xs text-muted-foreground flex items-center justify-center gap-1">
                <RotateCcw className="h-3 w-3" /> Click to flip
              </p>
            )}
          </div>
        </Card>
      </div>

      {/* Rating buttons — only show after flip */}
      {flipped && (
        <div className="space-y-3">
          <p className="text-center text-sm text-muted-foreground font-medium">How well did you know this?</p>
          <div className="grid grid-cols-4 gap-2">
            {[
              { label: "Forgot", quality: 0, color: "border-red-200 bg-red-50 hover:bg-red-100 dark:bg-red-900/20 dark:border-red-800 text-red-700 dark:text-red-400" },
              { label: "Hard", quality: 2, color: "border-orange-200 bg-orange-50 hover:bg-orange-100 dark:bg-orange-900/20 dark:border-orange-800 text-orange-700 dark:text-orange-400" },
              { label: "Good", quality: 3, color: "border-blue-200 bg-blue-50 hover:bg-blue-100 dark:bg-blue-900/20 dark:border-blue-800 text-blue-700 dark:text-blue-400" },
              { label: "Easy", quality: 5, color: "border-green-200 bg-green-50 hover:bg-green-100 dark:bg-green-900/20 dark:border-green-800 text-green-700 dark:text-green-400" },
            ].map(({ label, quality, color }) => (
              <button
                key={quality}
                onClick={() => handleRate(quality)}
                disabled={reviewCard.isPending}
                className={cn(
                  "py-3 rounded-xl border-2 text-sm font-semibold transition-all",
                  color
                )}
              >
                {label}
              </button>
            ))}
          </div>
          <p className="text-center text-xs text-muted-foreground">
            Your rating determines when this card appears next (spaced repetition)
          </p>
        </div>
      )}
    </div>
  );
}

/* ─── Deck card ─────────────────────────────────────────────────── */
function DeckCard({
  deck,
  onStudy,
  onDelete,
}: {
  deck: FlashcardDeck;
  onStudy: (deck: FlashcardDeck) => void;
  onDelete: (id: number) => void;
}) {
  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardHeader className="pb-2">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <CardTitle className="text-base truncate">{deck.name}</CardTitle>
            <CardDescription className="mt-0.5 text-xs truncate">{deck.subjectName}</CardDescription>
          </div>
          <div className="flex items-center gap-1.5 flex-shrink-0">
            {deck.isAiGenerated && (
              <Badge variant="secondary" className="gap-1 text-xs">
                <Sparkles className="h-3 w-3" /> AI
              </Badge>
            )}
            {deck.dueCount > 0 && (
              <Badge className="text-xs gap-1 bg-orange-500 hover:bg-orange-600">
                <Clock className="h-3 w-3" /> {deck.dueCount} due
              </Badge>
            )}
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        {deck.description && (
          <p className="text-xs text-muted-foreground line-clamp-2">{deck.description}</p>
        )}
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">{deck.cardCount} cards</span>
          <div className="flex items-center gap-2">
            <Button
              size="sm"
              variant="ghost"
              className="h-8 w-8 p-0 text-muted-foreground hover:text-destructive"
              onClick={() => onDelete(deck.id)}
            >
              <Trash2 className="h-3.5 w-3.5" />
            </Button>
            <Button
              size="sm"
              onClick={() => onStudy(deck)}
              className="gap-1"
              disabled={deck.cardCount === 0}
            >
              <PlayCircle className="h-4 w-4" />
              Study {deck.dueCount > 0 ? `(${deck.dueCount})` : ""}
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

/* ─── Generate dialog ───────────────────────────────────────────── */
function GenerateDialog({
  open,
  onOpenChange,
}: {
  open: boolean;
  onOpenChange: (v: boolean) => void;
}) {
  const { data: subjects = [] } = useQuery<Subject[]>({
    queryKey: ["subjects"],
    queryFn: () => apiGet<Subject[]>("/api/subjects"),
  });
  const generate = useGenerateDeck();
  const { toast } = useToast();
  const [subjectId, setSubjectId] = useState("");
  const [cardCount, setCardCount] = useState("15");

  const handleGenerate = async () => {
    if (!subjectId) {
      toast({ title: "Select a subject", variant: "destructive" });
      return;
    }
    try {
      const deck = await generate.mutateAsync({
        subjectId: Number(subjectId),
        cardCount: Number(cardCount),
      });
      toast({ title: "Deck created!", description: `${deck.cardCount} cards generated for "${deck.name}"` });
      onOpenChange(false);
    } catch (e: any) {
      toast({ title: "Failed to generate deck", description: e.message, variant: "destructive" });
    }
  };

  return (
    <DialogContent>
      <DialogHeader>
        <DialogTitle className="flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-primary" /> Generate Flashcards from Gaps
        </DialogTitle>
      </DialogHeader>
      <div className="space-y-4 mt-2">
        <div className="flex items-start gap-3 p-3 bg-primary/5 border border-primary/20 rounded-lg">
          <Brain className="h-5 w-5 text-primary flex-shrink-0 mt-0.5" />
          <p className="text-sm text-muted-foreground">
            AI will create flashcards specifically targeting your detected learning gaps for the selected subject.
          </p>
        </div>

        <div>
          <label className="text-sm font-medium">Subject</label>
          <Select value={subjectId} onValueChange={setSubjectId}>
            <SelectTrigger className="mt-1">
              <SelectValue placeholder="Choose a subject..." />
            </SelectTrigger>
            <SelectContent>
              {subjects.map(s => (
                <SelectItem key={s.id} value={String(s.id)}>{s.name}</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div>
          <label className="text-sm font-medium">Number of Cards</label>
          <Select value={cardCount} onValueChange={setCardCount}>
            <SelectTrigger className="mt-1"><SelectValue /></SelectTrigger>
            <SelectContent>
              {[10, 15, 20, 25, 30].map(n => (
                <SelectItem key={n} value={String(n)}>{n} cards</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <Button
          className="w-full gap-2"
          onClick={handleGenerate}
          disabled={generate.isPending || !subjectId}
        >
          {generate.isPending ? (
            <><div className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> Generating with AI...</>
          ) : (
            <><Sparkles className="h-4 w-4" /> Generate Deck</>
          )}
        </Button>
      </div>
    </DialogContent>
  );
}

/* ─── Main page ─────────────────────────────────────────────────── */
export default function FlashcardsPage() {
  const { data: decks = [], isLoading } = useDecks();
  const deleteDeck = useDeleteDeck();
  const { toast } = useToast();

  const [genOpen, setGenOpen] = useState(false);
  const [studyingDeck, setStudyingDeck] = useState<FlashcardDeck | null>(null);

  const { data: dueCards = [], isLoading: cardsLoading } = useDueCards(studyingDeck?.id ?? 0);

  const totalDue = decks.reduce((a, d) => a + d.dueCount, 0);
  const totalCards = decks.reduce((a, d) => a + d.cardCount, 0);

  const handleDelete = async (deckId: number) => {
    try {
      await deleteDeck.mutateAsync(deckId);
      toast({ title: "Deck deleted" });
    } catch (e: any) {
      toast({ title: "Failed to delete deck", description: e.message, variant: "destructive" });
    }
  };

  /* Study session mode */
  if (studyingDeck) {
    return (
      <div className="p-4 md:p-6 space-y-4 max-w-xl mx-auto">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" onClick={() => setStudyingDeck(null)} className="gap-1">
            ← Back
          </Button>
          <div className="min-w-0">
            <h1 className="font-bold truncate">{studyingDeck.name}</h1>
            <p className="text-xs text-muted-foreground">{studyingDeck.subjectName}</p>
          </div>
        </div>
        {cardsLoading ? (
          <div className="flex items-center justify-center py-16">
            <div className="h-8 w-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
          </div>
        ) : (
          <StudySession
            deck={studyingDeck}
            cards={dueCards}
            onFinish={() => setStudyingDeck(null)}
          />
        )}
      </div>
    );
  }

  /* Deck list mode */
  return (
    <div className="p-4 md:p-6 space-y-6 max-w-4xl">
      <div className="flex items-center justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Layers className="h-6 w-6 text-primary" /> Flashcards
          </h1>
          <p className="text-muted-foreground text-sm mt-1">
            Spaced repetition review of your weak concepts
          </p>
        </div>
        <Dialog open={genOpen} onOpenChange={setGenOpen}>
          <DialogTrigger asChild>
            <Button className="gap-2">
              <Sparkles className="h-4 w-4" /> Generate from Gaps
            </Button>
          </DialogTrigger>
          <GenerateDialog open={genOpen} onOpenChange={setGenOpen} />
        </Dialog>
      </div>

      {/* Stats */}
      {decks.length > 0 && (
        <div className="grid grid-cols-3 gap-4">
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold">{decks.length}</p>
              <p className="text-xs text-muted-foreground">Decks</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold">{totalCards}</p>
              <p className="text-xs text-muted-foreground">Total Cards</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className={cn("p-4 text-center", totalDue > 0 && "bg-orange-50 dark:bg-orange-900/10")}>
              <p className={cn("text-2xl font-bold", totalDue > 0 ? "text-orange-600 dark:text-orange-400" : "")}>
                {totalDue}
              </p>
              <p className="text-xs text-muted-foreground">Due for Review</p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Decks */}
      {isLoading ? (
        <div className="grid md:grid-cols-2 gap-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-40 bg-muted animate-pulse rounded-xl" />
          ))}
        </div>
      ) : decks.length === 0 ? (
        <Card className="text-center py-16">
          <CardContent className="space-y-4">
            <Layers className="h-12 w-12 mx-auto text-muted-foreground/40" />
            <div>
              <h3 className="font-semibold text-lg">No flashcard decks yet</h3>
              <p className="text-muted-foreground text-sm mt-1 max-w-sm mx-auto">
                Generate a deck from your learning gaps — AI will create targeted cards to help you review what you struggle with.
              </p>
            </div>
            <div className="flex items-start gap-3 p-3 bg-primary/5 border border-primary/20 rounded-lg max-w-sm mx-auto text-left">
              <AlertCircle className="h-4 w-4 text-primary flex-shrink-0 mt-0.5" />
              <p className="text-xs text-muted-foreground">
                Take a quiz first to detect your learning gaps, then come back here to generate flashcards from them.
              </p>
            </div>
            <Button onClick={() => setGenOpen(true)} className="gap-2">
              <Sparkles className="h-4 w-4" /> Generate Your First Deck
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid md:grid-cols-2 gap-4">
          {decks.map(deck => (
            <DeckCard
              key={deck.id}
              deck={deck}
              onStudy={setStudyingDeck}
              onDelete={handleDelete}
            />
          ))}
        </div>
      )}
    </div>
  );
}
