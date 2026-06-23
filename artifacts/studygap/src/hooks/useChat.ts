import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api";
import type { ChatMessage } from "@/lib/types";

export function useChatHistory() {
  return useQuery<ChatMessage[]>({
    queryKey: ["chat"],
    queryFn: () => apiGet<ChatMessage[]>("/api/chat/messages"),
    refetchOnWindowFocus: false,
  });
}

export function useSendMessage() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { message: string; subjectContext?: string }) =>
      apiPost<ChatMessage>("/api/chat/messages", data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["chat"] }),
  });
}
