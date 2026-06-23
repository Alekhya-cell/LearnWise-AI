import { useProgress } from "@/hooks/useProgress";
import { useQuizResults } from "@/hooks/useQuizzes";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart
} from "recharts";
import { TrendingUp, TrendingDown, Minus, Trophy, Flame, Target, BookOpen } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { format } from "date-fns";
import { cn } from "@/lib/utils";

export default function ProgressPage() {
  const { data: progress, isLoading: pLoading } = useProgress(undefined, 30);
  const { data: results = [], isLoading: rLoading } = useQuizResults();

  if (pLoading || rLoading) {
    return (
      <div className="p-6 space-y-4">
        {[...Array(3)].map((_, i) => <div key={i} className="h-48 bg-muted animate-pulse rounded-xl" />)}
      </div>
    );
  }

  const entries = progress?.entries || [];
  const chartData = entries.map(e => ({
    date: format(new Date(e.date), "MMM d"),
    score: Math.round(e.score),
    quizzes: e.quizCount,
  }));

  const trend = progress?.improvement ?? 0;
  const TrendIcon = trend > 2 ? TrendingUp : trend < -2 ? TrendingDown : Minus;
  const trendColor = trend > 2 ? "text-green-600" : trend < -2 ? "text-red-600" : "text-muted-foreground";

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <TrendingUp className="h-6 w-6 text-primary" /> My Progress
        </h1>
        <p className="text-muted-foreground text-sm mt-1">Last 30 days performance</p>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4 text-center">
            <Trophy className="h-6 w-6 mx-auto mb-2 text-yellow-500" />
            <p className="text-2xl font-bold">{progress?.averageScore ?? 0}%</p>
            <p className="text-xs text-muted-foreground">Average Score</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 text-center">
            <BookOpen className="h-6 w-6 mx-auto mb-2 text-primary" />
            <p className="text-2xl font-bold">{progress?.totalQuizzes ?? 0}</p>
            <p className="text-xs text-muted-foreground">Quizzes Taken</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 text-center">
            <TrendIcon className={cn("h-6 w-6 mx-auto mb-2", trendColor)} />
            <p className={cn("text-2xl font-bold", trendColor)}>
              {trend > 0 ? "+" : ""}{trend}%
            </p>
            <p className="text-xs text-muted-foreground">Improvement</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 text-center">
            <Flame className="h-6 w-6 mx-auto mb-2 text-orange-500" />
            <p className="text-2xl font-bold">{progress?.streak ?? 0}</p>
            <p className="text-xs text-muted-foreground">Day Streak</p>
          </CardContent>
        </Card>
      </div>

      {/* Progress chart */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">Score Over Time</CardTitle>
        </CardHeader>
        <CardContent>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="hsl(239,84%,67%)" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="hsl(239,84%,67%)" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v) => [`${v}%`, "Score"]} />
                <Area type="monotone" dataKey="score" stroke="hsl(239,84%,67%)" fill="url(#scoreGrad)" strokeWidth={2} dot={{ r: 4 }} />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-48 flex items-center justify-center text-muted-foreground text-sm text-center flex-col gap-2">
              <Target className="h-8 w-8 opacity-40" />
              <p>No quiz data yet. Take some quizzes to see your progress!</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Recent results list */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">Quiz History</CardTitle>
        </CardHeader>
        <CardContent>
          {results.length === 0 ? (
            <p className="text-center text-muted-foreground text-sm py-8">No results yet.</p>
          ) : (
            <div className="space-y-2">
              {results.slice(0, 20).map(r => (
                <div key={r.id} className="flex items-center justify-between gap-3 py-2.5 border-b border-border last:border-0">
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium truncate">{r.quizTitle}</p>
                    <div className="flex items-center gap-2 mt-0.5">
                      <span className="text-xs text-muted-foreground">{r.subjectName}</span>
                      <span className="text-xs text-muted-foreground">·</span>
                      <span className="text-xs text-muted-foreground">{r.correctAnswers}/{r.totalQuestions} correct</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <span className="text-xs text-muted-foreground">
                      {format(new Date(r.completedAt), "MMM d")}
                    </span>
                    <Badge variant={
                      r.score >= 80 ? "default" : r.score >= 60 ? "secondary" : "destructive"
                    } className="text-xs w-14 justify-center">
                      {Math.round(r.score)}%
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
