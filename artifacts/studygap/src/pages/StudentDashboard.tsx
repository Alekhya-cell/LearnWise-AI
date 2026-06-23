import { useStudentDashboard } from "@/hooks/useDashboard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, LineChart, Line, CartesianGrid
} from "recharts";
import {
  Brain, TrendingUp, Flame, ClipboardList, AlertTriangle, CheckCircle2, BookOpen
} from "lucide-react";
import { Link } from "wouter";
import { Button } from "@/components/ui/button";
import { format } from "date-fns";

function StatCard({ icon: Icon, label, value, sub, color }: {
  icon: React.ElementType; label: string; value: string | number; sub?: string; color: string;
}) {
  return (
    <Card>
      <CardContent className="p-5">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm text-muted-foreground">{label}</p>
            <p className="text-3xl font-bold mt-1">{value}</p>
            {sub && <p className="text-xs text-muted-foreground mt-1">{sub}</p>}
          </div>
          <div className={`p-2.5 rounded-xl ${color}`}>
            <Icon className="h-5 w-5" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

function severityColor(s: string) {
  if (s === "high") return "destructive";
  if (s === "medium") return "secondary";
  return "outline";
}

export default function StudentDashboard() {
  const { data: dash, isLoading } = useStudentDashboard();

  if (isLoading) {
    return (
      <div className="p-6 space-y-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="h-24 bg-muted animate-pulse rounded-xl" />
        ))}
      </div>
    );
  }

  if (!dash) return null;

  const weeklyData = dash.weeklyProgress.map(e => ({
    date: format(new Date(e.date), "EEE"),
    score: Math.round(e.score),
  }));

  const subjectData = dash.subjectProgress.map(s => ({
    name: s.subjectName.slice(0, 8),
    score: Math.round(s.averageScore),
  }));

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-7xl">
      <div>
        <h1 className="text-2xl font-bold">My Dashboard</h1>
        <p className="text-muted-foreground text-sm mt-1">Track your learning progress and gaps</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={ClipboardList} label="Quizzes Taken" value={dash.totalQuizzes}
          color="bg-primary/10 text-primary" />
        <StatCard icon={TrendingUp} label="Average Score" value={`${dash.averageScore}%`}
          color="bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400" />
        <StatCard icon={Brain} label="Active Gaps" value={dash.activeGaps}
          sub="concepts to work on"
          color="bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400" />
        <StatCard icon={Flame} label="Day Streak" value={`${dash.streak}🔥`}
          color="bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400" />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Weekly progress chart */}
        <Card className="lg:col-span-2">
          <CardHeader className="pb-2">
            <CardTitle className="text-base">Weekly Performance</CardTitle>
          </CardHeader>
          <CardContent>
            {weeklyData.length > 0 ? (
              <ResponsiveContainer width="100%" height={180}>
                <LineChart data={weeklyData}>
                  <CartesianGrid strokeDasharray="3 3" className="stroke-border" />
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <Tooltip formatter={(v) => [`${v}%`, "Score"]} />
                  <Line type="monotone" dataKey="score" stroke="hsl(239,84%,67%)" strokeWidth={2} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-40 flex flex-col items-center justify-center text-muted-foreground gap-2">
                <BookOpen className="h-8 w-8 opacity-40" />
                <p className="text-sm">Take quizzes to see your progress here</p>
                <Link href="/quizzes">
                  <Button size="sm">Start a Quiz</Button>
                </Link>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Subject breakdown */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-base">By Subject</CardTitle>
          </CardHeader>
          <CardContent>
            {subjectData.length > 0 ? (
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={subjectData} layout="vertical">
                  <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
                  <YAxis type="category" dataKey="name" tick={{ fontSize: 11 }} width={60} />
                  <Tooltip formatter={(v) => [`${v}%`, "Score"]} />
                  <Bar dataKey="score" fill="hsl(239,84%,67%)" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-40 flex items-center justify-center text-muted-foreground text-sm text-center">
                Complete quizzes to see subject scores
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Top gaps */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-base">Top Learning Gaps</CardTitle>
            <Link href="/gaps">
              <Button variant="ghost" size="sm" className="text-xs">View All</Button>
            </Link>
          </CardHeader>
          <CardContent className="space-y-3">
            {dash.topGaps.length === 0 ? (
              <div className="flex items-center gap-2 text-green-600 dark:text-green-400 py-4">
                <CheckCircle2 className="h-5 w-5" />
                <span className="text-sm">No active learning gaps — great work!</span>
              </div>
            ) : (
              dash.topGaps.map(gap => (
                <div key={gap.id} className="flex items-center justify-between gap-2 py-1.5 border-b border-border last:border-0">
                  <div className="flex items-center gap-2 min-w-0">
                    <AlertTriangle className="h-4 w-4 text-orange-500 flex-shrink-0" />
                    <span className="text-sm font-medium truncate">{gap.concept}</span>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <span className="text-xs text-muted-foreground">{gap.subjectName}</span>
                    <Badge variant={severityColor(gap.severity) as any} className="text-xs capitalize">
                      {gap.severity}
                    </Badge>
                  </div>
                </div>
              ))
            )}
          </CardContent>
        </Card>

        {/* Recent results */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-base">Recent Quizzes</CardTitle>
            <Link href="/quizzes">
              <Button variant="ghost" size="sm" className="text-xs">Take Quiz</Button>
            </Link>
          </CardHeader>
          <CardContent className="space-y-3">
            {dash.recentResults.length === 0 ? (
              <div className="py-6 text-center">
                <ClipboardList className="h-8 w-8 mx-auto mb-2 text-muted-foreground/50" />
                <p className="text-sm text-muted-foreground">No quizzes taken yet</p>
                <Link href="/quizzes">
                  <Button size="sm" className="mt-3">Start Your First Quiz</Button>
                </Link>
              </div>
            ) : (
              dash.recentResults.map(r => (
                <div key={r.id} className="flex items-center justify-between py-1.5 border-b border-border last:border-0">
                  <div className="min-w-0">
                    <p className="text-sm font-medium truncate">{r.quizTitle}</p>
                    <p className="text-xs text-muted-foreground">{r.subjectName} · {format(new Date(r.completedAt), "MMM d")}</p>
                  </div>
                  <div className={`text-sm font-bold px-2 py-0.5 rounded-lg ${
                    r.score >= 80 ? "text-green-700 bg-green-100 dark:text-green-400 dark:bg-green-900/30"
                      : r.score >= 60 ? "text-yellow-700 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/30"
                      : "text-red-700 bg-red-100 dark:text-red-400 dark:bg-red-900/30"
                  }`}>
                    {Math.round(r.score)}%
                  </div>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
