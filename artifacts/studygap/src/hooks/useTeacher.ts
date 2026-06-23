import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import type { StudentSummary } from "@/lib/types";

export function useStudents() {
  return useQuery<StudentSummary[]>({
    queryKey: ["students"],
    queryFn: () => apiGet<StudentSummary[]>("/api/teacher/students"),
  });
}

export function useStudentDetail(id: number) {
  return useQuery({
    queryKey: ["student", id],
    queryFn: () => apiGet<any>(`/api/teacher/students/${id}`),
    enabled: !!id,
  });
}

export function useClassAnalytics(subjectId?: number) {
  const qs = subjectId ? `?subjectId=${subjectId}` : "";
  return useQuery({
    queryKey: ["analytics", subjectId],
    queryFn: () => apiGet<any>(`/api/teacher/analytics${qs}`),
  });
}
