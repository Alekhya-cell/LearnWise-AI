import { useClassAnalytics } from "@/hooks/useTeacher";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, CartesianGrid
} from "recharts";
import { BarChart3, Brain, Users, TrendingUp } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { format } from "date-fns";

const COLORS = ["#6366f1", "#22c55e", "#f59e0b", "#a855f7", "#ef4444"];

export default function AnalyticsPage() {
  const { data: analytics, isLoading } = useClassAnalytics();

  if (isLoading) {
    return (
      <div className="p-6 space-y-4">
        {[...Array(4)].map((_, i) => <div key={i} className="h-48 bg-muted animate-pulse rounded-xl" />)}
      </div>
    );
  }
  if (!analytics) return null;

  const trendData = (analytics.weeklyTrend || []).map((r: any) => ({
    date: format(new Date(r.date), "MMM d"),
    score: Math.round(r.score),
    quizzes: r.quizCount,
  }));

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-5xl">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <BarChart3 className="h-6 w-6 text-primary" /> Class Analytics
        </h1>
        <p className="text-muted-foreground text-sm mt-1">Insights across all students</p>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        <Card>
          <CardContent className="p-5 flex items-center gap-4">
            <Users className="h-8 w-8 text-primary" />
            <div>
              <p className="text-3xl font-bold">{analytics.totalStudents}</p>
              <p className="text-sm text-muted-foreground">Total Students</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5 flex items-center gap-4">
            <TrendingUp className="h-8 w-8 text-green-600" />
            <div>
              <p className="text-3xl font-bold">{analytics.averageScore}%</p>
              <p className="text-sm text-muted-foreground">Class Average</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Score distribution */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-base">Score Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            {(analytics.scoreDistribution || []).length > 0 ? (
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={analytics.scoreDistribution}>
                  <XAxis dataKey="range" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="hsl(239,84%,67%)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-40 flex items-center justify-center text-muted-foreground text-sm">
                No data yet
              </div>
            )}
          </CardContent>
        </Card>

        {/* Common gaps */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-base flex items-center gap-2">
              <Brain className="h-4 w-4 text-primary" /> Most Common Gaps
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {(analytics.commonGaps || []).length === 0 ? (
              <p className="text-sm text-muted-foreground text-center py-8">No gaps detected</p>
            ) : (
              (analytics.commonGaps || []).slice(0, 8).map((g: any, i: number) => (
                <div key={i} className="flex items-center justify-between gap-2 py-1.5 border-b border-border last:border-0">
                  <span className="text-sm truncate">{g.concept}</span>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <span className="text-xs text-muted-foreground">{g.studentCount} students</span>
                    <Badge variant={g.severity === "high" ? "destructive" : "secondary"} className="text-xs capitalize">
                      {g.severity}
                    </Badge>
                  </div>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>

      {/* Weekly trend */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">Class Score Trend (30 Days)</CardTitle>
        </CardHeader>
        <CardContent>
          {trendData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v) => [`${v}%`, "Avg Score"]} />
                <Line type="monotone" dataKey="score" stroke="hsl(239,84%,67%)" strokeWidth={2} dot={{ r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-40 flex items-center justify-center text-muted-foreground text-sm">
              No trend data available yet
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
