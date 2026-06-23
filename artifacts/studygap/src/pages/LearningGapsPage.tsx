import { useLearningGaps, useAnalyzeGaps, useResolveGap } from "@/hooks/useLearningGaps";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Brain, RefreshCw, CheckCircle2, AlertTriangle, BookOpen, Lightbulb } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { format } from "date-fns";
import { cn } from "@/lib/utils";

const SEV_CONFIG = {
  high: { color: "text-red-600 dark:text-red-400", bg: "bg-red-100 dark:bg-red-900/20", badge: "destructive", pct: 90 },
  medium: { color: "text-yellow-600 dark:text-yellow-400", bg: "bg-yellow-100 dark:bg-yellow-900/20", badge: "secondary", pct: 55 },
  low: { color: "text-green-600 dark:text-green-400", bg: "bg-green-100 dark:bg-green-900/20", badge: "outline", pct: 25 },
};

export default function LearningGapsPage() {
  const { data: gaps = [], isLoading } = useLearningGaps();
  const analyzeGaps = useAnalyzeGaps();
  const resolveGap = useResolveGap();
  const { toast } = useToast();

  const activeGaps = gaps.filter(g => !g.resolved);
  const resolvedGaps = gaps.filter(g => g.resolved);

  const handleAnalyze = async () => {
    try {
      const r = await analyzeGaps.mutateAsync();
      toast({ title: "Analysis complete!", description: r.summary.slice(0, 100) });
    } catch (e: any) {
      toast({ title: "Analysis failed", description: e.message, variant: "destructive" });
    }
  };

  const handleResolve = async (gapId: number, concept: string) => {
    try {
      await resolveGap.mutateAsync(gapId);
      toast({ title: `Resolved: ${concept}`, description: "Great work overcoming this gap!" });
    } catch (e: any) {
      toast({ title: "Failed", description: e.message, variant: "destructive" });
    }
  };

  // Group by subject
  const bySubject = activeGaps.reduce<Record<string, typeof activeGaps>>((acc, g) => {
    const key = g.subjectName;
    if (!acc[key]) acc[key] = [];
    acc[key].push(g);
    return acc;
  }, {});

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-4xl">
      <div className="flex items-center justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Brain className="h-6 w-6 text-primary" /> Learning Gaps
          </h1>
          <p className="text-muted-foreground text-sm mt-1">
            {activeGaps.length} active gap{activeGaps.length !== 1 ? "s" : ""} detected
          </p>
        </div>
        <Button onClick={handleAnalyze} disabled={analyzeGaps.isPending} variant="outline" className="gap-2">
          {analyzeGaps.isPending
            ? <><RefreshCw className="h-4 w-4 animate-spin" /> Analyzing...</>
            : <><RefreshCw className="h-4 w-4" /> Re-analyze</>}
        </Button>
      </div>

      {isLoading ? (
        <div className="space-y-4">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="h-36 bg-muted animate-pulse rounded-xl" />
          ))}
        </div>
      ) : activeGaps.length === 0 ? (
        <Card className="text-center py-16">
          <CardContent>
            <CheckCircle2 className="h-12 w-12 mx-auto mb-4 text-green-500" />
            <h3 className="font-semibold text-lg">No Active Gaps</h3>
            <p className="text-muted-foreground text-sm mt-1 max-w-sm mx-auto">
              You're on track! Take more quizzes to continue tracking your knowledge, or click Re-analyze.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-6">
          {Object.entries(bySubject).map(([subject, subjectGaps]) => (
            <div key={subject}>
              <h2 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-3 flex items-center gap-2">
                <BookOpen className="h-4 w-4" /> {subject}
              </h2>
              <div className="grid md:grid-cols-2 gap-4">
                {subjectGaps.map(gap => {
                  const cfg = SEV_CONFIG[gap.severity] || SEV_CONFIG.low;
                  return (
                    <Card key={gap.id} className="relative overflow-hidden">
                      <div className={cn("absolute left-0 top-0 bottom-0 w-1", {
                        "bg-red-500": gap.severity === "high",
                        "bg-yellow-500": gap.severity === "medium",
                        "bg-green-500": gap.severity === "low",
                      })} />
                      <CardHeader className="pb-2 pl-5">
                        <div className="flex items-start justify-between gap-2">
                          <CardTitle className="text-base">{gap.concept}</CardTitle>
                          <Badge variant={cfg.badge as any} className="text-xs capitalize flex-shrink-0">
                            {gap.severity}
                          </Badge>
                        </div>
                      </CardHeader>
                      <CardContent className="pl-5 space-y-3">
                        <div className="space-y-1">
                          <div className="flex justify-between text-xs text-muted-foreground">
                            <span>Gap severity</span>
                            <span>{gap.occurrences}x detected</span>
                          </div>
                          <Progress value={cfg.pct} className="h-1.5" />
                        </div>

                        {gap.recommendations.length > 0 && (
                          <div className="space-y-1">
                            <p className="text-xs font-medium flex items-center gap-1 text-muted-foreground">
                              <Lightbulb className="h-3 w-3" /> Recommendations
                            </p>
                            <ul className="space-y-0.5">
                              {gap.recommendations.slice(0, 2).map((r, i) => (
                                <li key={i} className="text-xs text-muted-foreground flex gap-1.5">
                                  <span className="text-primary mt-0.5">•</span> {r}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}

                        <div className="flex items-center justify-between pt-1">
                          <span className="text-xs text-muted-foreground">
                            {format(new Date(gap.detectedAt), "MMM d")}
                          </span>
                          <Button
                            size="sm"
                            variant="outline"
                            className="h-7 text-xs gap-1"
                            onClick={() => handleResolve(gap.id, gap.concept)}
                            disabled={resolveGap.isPending}
                          >
                            <CheckCircle2 className="h-3 w-3" /> Mark Resolved
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      )}

      {resolvedGaps.length > 0 && (
        <div>
          <h2 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-3">
            Resolved ({resolvedGaps.length})
          </h2>
          <div className="grid md:grid-cols-2 gap-3">
            {resolvedGaps.map(gap => (
              <div key={gap.id} className="flex items-center gap-2 px-4 py-2 rounded-lg bg-muted/50 text-muted-foreground">
                <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                <span className="text-sm line-through">{gap.concept}</span>
                <span className="text-xs ml-auto">{gap.subjectName}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
