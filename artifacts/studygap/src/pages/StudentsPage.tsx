import { useState } from "react";
import { useStudents } from "@/hooks/useTeacher";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Users, Search, AlertTriangle, Trophy, BookOpen } from "lucide-react";
import { Link } from "wouter";
import { format } from "date-fns";

export default function StudentsPage() {
  const { data: students = [], isLoading } = useStudents();
  const [search, setSearch] = useState("");

  const filtered = students.filter(s => {
    const name = `${s.firstName || ""} ${s.lastName || ""} ${s.email}`.toLowerCase();
    return name.includes(search.toLowerCase());
  });

  return (
    <div className="p-4 md:p-6 space-y-6 max-w-5xl">
      <div className="flex items-center justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Users className="h-6 w-6 text-primary" /> Students
          </h1>
          <p className="text-muted-foreground text-sm mt-1">{students.length} students enrolled</p>
        </div>
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search students..."
            className="pl-9 w-60"
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[...Array(5)].map((_, i) => <div key={i} className="h-20 bg-muted animate-pulse rounded-xl" />)}
        </div>
      ) : filtered.length === 0 ? (
        <Card className="text-center py-16">
          <CardContent>
            <Users className="h-12 w-12 mx-auto mb-4 text-muted-foreground/40" />
            <h3 className="font-semibold text-lg">No students found</h3>
            <p className="text-muted-foreground text-sm mt-1">
              {search ? "Try a different search" : "Students will appear here once they sign up"}
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {filtered.map(s => (
            <Card key={s.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-4">
                <div className="flex items-center justify-between gap-4">
                  <div className="flex items-center gap-4 min-w-0">
                    <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0 text-primary font-bold text-sm">
                      {(s.firstName?.[0] || s.email[0]).toUpperCase()}
                    </div>
                    <div className="min-w-0">
                      <p className="font-medium truncate">
                        {s.firstName && s.lastName ? `${s.firstName} ${s.lastName}` : s.email}
                      </p>
                      <p className="text-xs text-muted-foreground">{s.email}</p>
                      {s.grade && <p className="text-xs text-muted-foreground">Grade {s.grade}</p>}
                    </div>
                  </div>

                  <div className="hidden md:flex items-center gap-6 flex-shrink-0">
                    <div className="text-center">
                      <p className="text-lg font-bold">{s.averageScore}%</p>
                      <p className="text-xs text-muted-foreground">Avg Score</p>
                    </div>
                    <div className="text-center">
                      <p className="text-lg font-bold">{s.totalQuizzes}</p>
                      <p className="text-xs text-muted-foreground">Quizzes</p>
                    </div>
                    <div className="text-center">
                      <p className={`text-lg font-bold ${s.activeGaps > 3 ? "text-red-600" : s.activeGaps > 1 ? "text-yellow-600" : "text-green-600"}`}>
                        {s.activeGaps}
                      </p>
                      <p className="text-xs text-muted-foreground">Gaps</p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 flex-shrink-0">
                    {s.activeGaps > 3 && (
                      <Badge variant="destructive" className="text-xs gap-1">
                        <AlertTriangle className="h-3 w-3" /> At Risk
                      </Badge>
                    )}
                    {s.averageScore >= 85 && (
                      <Badge variant="default" className="text-xs gap-1">
                        <Trophy className="h-3 w-3" /> Top
                      </Badge>
                    )}
                    <Link href={`/teacher/students/${s.id}`}>
                      <Button size="sm" variant="outline">View</Button>
                    </Link>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
