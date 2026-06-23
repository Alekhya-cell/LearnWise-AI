import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPut } from "@/lib/api";
import type { User } from "@/lib/types";

export function useProfile() {
  return useQuery<User>({
    queryKey: ["profile"],
    queryFn: () => apiGet<User>("/api/users/me"),
    retry: 1,
  });
}

export function useUpdateProfile() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Partial<User>) => apiPut<User>("/api/users/me", data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["profile"] }),
  });
}
