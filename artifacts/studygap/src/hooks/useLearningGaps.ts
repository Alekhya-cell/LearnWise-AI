import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api";
import type { LearningGap } from "@/lib/types";

export function useLearningGaps(subjectId?: number) {
  const params = subjectId ? `?subjectId=${subjectId}` : "";
  return useQuery<LearningGap[]>({
    queryKey: ["learning-gaps", subjectId],
    queryFn: () => apiGet<LearningGap[]>(`/api/learning-gaps${params}`),
  });
}

export function useAnalyzeGaps() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => apiPost<{ totalGaps: number; newGaps: number; gaps: LearningGap[]; summary: string }>("/api/learning-gaps/analyze"),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["learning-gaps"] }),
  });
}

export function useResolveGap() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (gapId: number) => apiPost<LearningGap>(`/api/learning-gaps/${gapId}/resolve`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["learning-gaps"] }),
  });
}
