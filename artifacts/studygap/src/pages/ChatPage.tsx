import { useState, useRef, useEffect } from "react";
import { useChatHistory, useSendMessage } from "@/hooks/useChat";
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import type { Subject } from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Card, CardContent } from "@/components/ui/card";
import { Send, Bot, User, BookOpen, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";
import { format } from "date-fns";

const SUGGESTIONS = [
  "Explain quadratic equations with examples",
  "What is photosynthesis?",
  "Help me understand the French Revolution",
  "What are Newton's laws of motion?",
];

export default function ChatPage() {
  const { data: history = [], isLoading } = useChatHistory();
  const { data: subjects = [] } = useQuery<Subject[]>({
    queryKey: ["subjects"],
    queryFn: () => apiGet<Subject[]>("/api/subjects"),
  });
  const sendMsg = useSendMessage();

  const [message, setMessage] = useState("");
  const [subjectContext, setSubjectContext] = useState<string>("");
  const [isTyping, setIsTyping] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history, isTyping]);

  const handleSend = async (msg?: string) => {
    const text = (msg || message).trim();
    if (!text || sendMsg.isPending) return;
    setMessage("");
    setIsTyping(true);
    try {
      await sendMsg.mutateAsync({
        message: text,
        subjectContext: subjectContext || undefined,
      });
    } finally {
      setIsTyping(false);
      inputRef.current?.focus();
    }
  };

  return (
    <div className="flex flex-col h-full max-h-screen">
      {/* Header */}
      <div className="px-4 py-3 border-b border-border bg-card flex items-center justify-between gap-4 flex-shrink-0">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-primary/10">
            <Bot className="h-5 w-5 text-primary" />
          </div>
          <div>
            <h1 className="font-bold leading-none">AI Tutor</h1>
            <p className="text-xs text-muted-foreground mt-0.5">Powered by GPT-4o mini</p>
          </div>
        </div>
        <Select value={subjectContext} onValueChange={setSubjectContext}>
          <SelectTrigger className="w-40 h-8 text-xs">
            <SelectValue placeholder="All subjects" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="">All subjects</SelectItem>
            {subjects.map(s => (
              <SelectItem key={s.id} value={s.name}>{s.name}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {isLoading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
          </div>
        ) : history.length === 0 ? (
          <div className="text-center py-8 space-y-6">
            <div>
              <div className="inline-flex p-4 rounded-full bg-primary/10 mb-3">
                <Bot className="h-8 w-8 text-primary" />
              </div>
              <h2 className="font-bold text-xl">Hi! I'm your AI Tutor</h2>
              <p className="text-muted-foreground text-sm mt-1 max-w-sm mx-auto">
                Ask me anything about your subjects. I'll help explain concepts, answer questions, and guide your learning based on your gaps.
              </p>
            </div>
            <div className="grid sm:grid-cols-2 gap-2 max-w-lg mx-auto">
              {SUGGESTIONS.map((s, i) => (
                <button
                  key={i}
                  onClick={() => handleSend(s)}
                  className="text-left px-4 py-3 rounded-xl border border-border hover:border-primary/50 hover:bg-muted/50 transition-colors text-sm text-muted-foreground"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {history.map(msg => (
              <div key={msg.id} className={cn(
                "flex gap-3 max-w-3xl",
                msg.role === "user" ? "ml-auto flex-row-reverse" : ""
              )}>
                <div className={cn(
                  "flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center",
                  msg.role === "user" ? "bg-primary text-white" : "bg-muted"
                )}>
                  {msg.role === "user"
                    ? <User className="h-4 w-4" />
                    : <Bot className="h-4 w-4 text-primary" />}
                </div>
                <div className={cn(
                  "rounded-2xl px-4 py-3 max-w-[80%] text-sm leading-relaxed",
                  msg.role === "user"
                    ? "bg-primary text-primary-foreground rounded-tr-sm"
                    : "bg-card border border-border rounded-tl-sm"
                )}>
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  {msg.subjectContext && (
                    <span className={cn(
                      "text-xs mt-1 flex items-center gap-1",
                      msg.role === "user" ? "text-primary-foreground/60" : "text-muted-foreground"
                    )}>
                      <BookOpen className="h-3 w-3" /> {msg.subjectContext}
                    </span>
                  )}
                </div>
              </div>
            ))}
            {isTyping && (
              <div className="flex gap-3 max-w-3xl">
                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-muted flex items-center justify-center">
                  <Bot className="h-4 w-4 text-primary" />
                </div>
                <div className="bg-card border border-border rounded-2xl rounded-tl-sm px-4 py-3">
                  <div className="flex gap-1.5">
                    {[0, 1, 2].map(i => (
                      <div key={i} className="w-2 h-2 rounded-full bg-muted-foreground animate-bounce"
                        style={{ animationDelay: `${i * 0.15}s` }} />
                    ))}
                  </div>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </>
        )}
      </div>

      {/* Input */}
      <div className="p-4 border-t border-border bg-card flex-shrink-0">
        <div className="flex gap-2 max-w-3xl mx-auto">
          <Input
            ref={inputRef}
            value={message}
            onChange={e => setMessage(e.target.value)}
            onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); } }}
            placeholder="Ask your AI tutor anything..."
            className="flex-1"
            disabled={sendMsg.isPending}
          />
          <Button onClick={() => handleSend()} disabled={!message.trim() || sendMsg.isPending} size="icon">
            {sendMsg.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          </Button>
        </div>
        <p className="text-center text-xs text-muted-foreground mt-2">
          AI responses are for educational purposes. Always verify important information.
        </p>
      </div>
    </div>
  );
}
