import { useTeacherDashboard } from "@/hooks/useDashboard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend
} from "recharts";
import { Users, ClipboardList, Brain, TrendingUp, AlertTriangle, Star } from "lucide-react";
import { Link } from "wouter";
import { format } from "date-fns";

const COLORS = ["#6366f1", "#22c55e", "#f59e0b", "#a855f7", "#ef4444"];

export default function TeacherDashboard() {
  const { data: dash, isLoading } = useTeacherDashboard();

  if (isLoading) {
    return (
      <div className="p-6 space-y-4">
        {[...Array(4)].map((_, i) => <div key={i} className="h-24 bg-muted animate-pulse rounded-xl" />)}
      </div>
    );
  }
  if (!dash) return null;

  const statCards = [
    { icon: Users, label: "Total Students", value: dash.totalStudents, color: "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400" },
    { icon: ClipboardList, label: "Total Quizzes", value: dash.totalQuizzes, color: "bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400" },
    { icon: TrendingUp, label: "Class Average", value: `${dash.classAverageScore}%`, color: "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400" },
    { icon: Brain, label: "Active Gaps", value: dash.activeGaps, color: "bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400" },
  ];

  const pieData = dash.subjectBreakdown.map((s, i) => ({
    name: s.subjectName, value: s.studentCount, color: COLORS[i % COLORS.length],
  }));

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-7xl">
      <div>
        <h1 className="text-2xl font-bold">Teacher Dashboard</h1>
        <p className="text-muted-foreground text-sm mt-1">Overview of your class performance</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map(({ icon: Icon, label, value, color }) => (
          <Card key={label}>
            <CardContent className="p-5">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">{label}</p>
                  <p className="text-3xl font-bold mt-1">{value}</p>
                </div>
                <div className={`p-2.5 rounded-xl ${color}`}>
                  <Icon className="h-5 w-5" />
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Subject performance */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-base">Average Score by Subject</CardTitle>
          </CardHeader>
          <CardContent>
            {dash.subjectBreakdown.length > 0 ? (
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={dash.subjectBreakdown.map(s => ({ name: s.subjectName.slice(0, 10), score: Math.round(s.averageScore) }))}>
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v) => [`${v}%`, "Avg Score"]} />
                  <Bar dataKey="score" fill="hsl(239,84%,67%)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-40 flex items-center justify-center text-muted-foreground text-sm">
                No quiz data yet
              </div>
            )}
          </CardContent>
        </Card>

        {/* At-risk students */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-base flex items-center gap-2">
              <AlertTriangle className="h-4 w-4 text-orange-500" /> At-Risk Students
            </CardTitle>
            <Link href="/teacher/students">
              <Button variant="ghost" size="sm" className="text-xs">View All</Button>
            </Link>
          </CardHeader>
          <CardContent>
            {dash.atRiskStudents.length === 0 ? (
              <div className="py-6 text-center text-muted-foreground text-sm">
                No at-risk students detected
              </div>
            ) : (
              <div className="space-y-3">
                {dash.atRiskStudents.map(s => (
                  <div key={s.id} className="flex items-center justify-between gap-3 py-1.5 border-b border-border last:border-0">
                    <div className="min-w-0">
                      <p className="text-sm font-medium truncate">
                        {s.firstName && s.lastName ? `${s.firstName} ${s.lastName}` : s.email}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {s.activeGaps} gap{s.activeGaps !== 1 ? "s" : ""} · {s.totalQuizzes} quizzes
                      </p>
                    </div>
                    <Badge variant={s.averageScore < 50 ? "destructive" : "secondary"} className="text-xs">
                      {s.averageScore}%
                    </Badge>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Top students */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-base flex items-center gap-2">
              <Star className="h-4 w-4 text-yellow-500" /> Top Students
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {dash.topStudents.length === 0 ? (
              <p className="text-sm text-muted-foreground text-center py-4">No student data yet</p>
            ) : (
              dash.topStudents.map((s, i) => (
                <div key={s.id} className="flex items-center gap-3 py-1.5">
                  <span className={`text-lg font-bold w-6 text-center ${
                    i === 0 ? "text-yellow-500" : i === 1 ? "text-gray-400" : i === 2 ? "text-orange-500" : "text-muted-foreground"
                  }`}>
                    {i + 1}
                  </span>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">
                      {s.firstName && s.lastName ? `${s.firstName} ${s.lastName}` : s.email}
                    </p>
                    <p className="text-xs text-muted-foreground">{s.totalQuizzes} quizzes</p>
                  </div>
                  <Badge variant="outline" className="text-xs font-bold">{s.averageScore}%</Badge>
                </div>
              ))
            )}
          </CardContent>
        </Card>

        {/* Recent activity */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-base">Recent Activity</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {dash.recentActivity.length === 0 ? (
              <p className="text-sm text-muted-foreground text-center py-4">No recent activity</p>
            ) : (
              dash.recentActivity.slice(0, 8).map(a => (
                <div key={a.id} className="flex items-center gap-2 py-1.5 border-b border-border last:border-0">
                  <div className="flex-1 min-w-0">
                    <p className="text-xs text-muted-foreground truncate">
                      <span className="font-medium text-foreground">{a.studentName || "Student"}</span> — {a.description}
                    </p>
                  </div>
                  <div className="flex items-center gap-1.5 flex-shrink-0">
                    {a.score !== null && (
                      <Badge variant={a.score >= 70 ? "default" : "destructive"} className="text-xs">
                        {Math.round(a.score ?? 0)}%
                      </Badge>
                    )}
                    <span className="text-xs text-muted-foreground">
                      {format(new Date(a.createdAt), "MMM d")}
                    </span>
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
