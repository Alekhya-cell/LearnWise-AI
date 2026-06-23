import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPost, apiDelete } from "@/lib/api";
import type { Quiz, QuizResult } from "@/lib/types";

export function useQuizzes(subjectId?: number) {
  const params = subjectId ? `?subjectId=${subjectId}` : "";
  return useQuery<Quiz[]>({
    queryKey: ["quizzes", subjectId],
    queryFn: () => apiGet<Quiz[]>(`/api/quizzes${params}`),
  });
}

export function useQuiz(id: number) {
  return useQuery<Quiz>({
    queryKey: ["quiz", id],
    queryFn: () => apiGet<Quiz>(`/api/quizzes/${id}`),
    enabled: !!id,
  });
}

export function useGenerateQuiz() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: {
      subjectId: number;
      topic: string;
      difficulty: string;
      questionCount: number;
      focusOnGaps?: boolean;
    }) => apiPost<Quiz>("/api/quizzes/generate", data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["quizzes"] }),
  });
}

export function useSubmitQuiz() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ quizId, answers, timeTaken }: { quizId: number; answers: number[]; timeTaken?: number }) =>
      apiPost<QuizResult>(`/api/quizzes/${quizId}/attempt`, { answers, timeTaken }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["quiz-results"] });
      qc.invalidateQueries({ queryKey: ["learning-gaps"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
      qc.invalidateQueries({ queryKey: ["progress"] });
    },
  });
}

export function useQuizResults() {
  return useQuery<QuizResult[]>({
    queryKey: ["quiz-results"],
    queryFn: () => apiGet<QuizResult[]>("/api/quiz-results"),
  });
}
