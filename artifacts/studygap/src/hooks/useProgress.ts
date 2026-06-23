import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import type { Progress } from "@/lib/types";

export function useProgress(subjectId?: number, days?: number) {
  const params = new URLSearchParams();
  if (subjectId) params.set("subjectId", String(subjectId));
  if (days) params.set("days", String(days));
  const qs = params.toString() ? `?${params}` : "";
  return useQuery<Progress>({
    queryKey: ["progress", subjectId, days],
    queryFn: () => apiGet<Progress>(`/api/progress${qs}`),
  });
}
