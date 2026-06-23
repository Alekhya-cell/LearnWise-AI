import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPost, apiDelete } from "@/lib/api";

export interface FlashcardDeck {
  id: number;
  name: string;
  description?: string;
  subjectId: number;
  subjectName: string;
  cardCount: number;
  dueCount: number;
  isAiGenerated: boolean;
  createdAt: string;
}

export interface Flashcard {
  id: number;
  deckId: number;
  front: string;
  back: string;
  concept?: string;
  difficulty: string;
  lastReviewed?: string;
  nextReview?: string;
  easeFactor: number;
  interval: number;
  repetitions: number;
}

export function useDecks() {
  return useQuery<FlashcardDeck[]>({
    queryKey: ["flashcard-decks"],
    queryFn: () => apiGet<FlashcardDeck[]>("/api/flashcards/decks"),
  });
}

export function useDueCards(deckId: number) {
  return useQuery<Flashcard[]>({
    queryKey: ["flashcard-due", deckId],
    queryFn: () => apiGet<Flashcard[]>(`/api/flashcards/decks/${deckId}/study`),
    enabled: !!deckId,
  });
}

export function useGenerateDeck() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { subjectId: number; concepts?: string[]; cardCount?: number; name?: string }) =>
      apiPost<FlashcardDeck>("/api/flashcards/decks/generate", data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["flashcard-decks"] }),
  });
}

export function useReviewCard() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ cardId, quality }: { cardId: number; quality: number }) =>
      apiPost<Flashcard>(`/api/flashcards/cards/${cardId}/review`, { quality }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["flashcard-due"] });
      qc.invalidateQueries({ queryKey: ["flashcard-decks"] });
    },
  });
}

export function useDeleteDeck() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (deckId: number) => apiDelete(`/api/flashcards/decks/${deckId}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["flashcard-decks"] }),
  });
}
