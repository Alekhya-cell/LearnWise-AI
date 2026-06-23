import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import type { StudentDashboard, TeacherDashboard } from "@/lib/types";

export function useStudentDashboard() {
  return useQuery<StudentDashboard>({
    queryKey: ["dashboard", "student"],
    queryFn: () => apiGet<StudentDashboard>("/api/dashboard/student"),
  });
}

export function useTeacherDashboard() {
  return useQuery<TeacherDashboard>({
    queryKey: ["dashboard", "teacher"],
    queryFn: () => apiGet<TeacherDashboard>("/api/dashboard/teacher"),
  });
}
