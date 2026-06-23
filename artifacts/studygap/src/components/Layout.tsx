import { useUser, UserButton, SignOutButton } from "@clerk/clerk-react";
import { Link, useLocation } from "wouter";
import {
  BookOpen, LayoutDashboard, Brain, MessageSquare,
  TrendingUp, ClipboardList, Users, BarChart3, Menu, Layers
} from "lucide-react";
import { useState } from "react";
import { cn } from "@/lib/utils";
import type { User } from "@/lib/types";

interface LayoutProps {
  children: React.ReactNode;
  profile?: User | null;
}

const studentNav = [
  { href: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
  { href: "/quizzes", icon: ClipboardList, label: "Quizzes" },
  { href: "/flashcards", icon: Layers, label: "Flashcards" },
  { href: "/gaps", icon: Brain, label: "Learning Gaps" },
  { href: "/chat", icon: MessageSquare, label: "AI Tutor" },
  { href: "/progress", icon: TrendingUp, label: "Progress" },
];

const teacherNav = [
  { href: "/teacher", icon: LayoutDashboard, label: "Dashboard" },
  { href: "/teacher/students", icon: Users, label: "Students" },
  { href: "/teacher/analytics", icon: BarChart3, label: "Analytics" },
  { href: "/quizzes", icon: ClipboardList, label: "Quizzes" },
];

export default function Layout({ children, profile }: LayoutProps) {
  const { user } = useUser();
  const [location] = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);

  const isTeacher = profile?.role === "teacher";
  const nav = isTeacher ? teacherNav : studentNav;

  const displayName = profile?.firstName
    ? `${profile.firstName} ${profile.lastName || ""}`.trim()
    : user?.emailAddresses[0]?.emailAddress?.split("@")[0] || "User";

  const Sidebar = () => (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-3 px-4 py-5 border-b border-sidebar-border">
        <div className="p-2 rounded-xl bg-primary/20">
          <BookOpen className="h-5 w-5 text-primary" />
        </div>
        <div>
          <span className="text-sidebar-foreground font-bold text-lg leading-none">StudyGap</span>
          <span className="text-primary font-bold text-lg leading-none"> AI</span>
          <p className="text-xs text-sidebar-foreground/50 mt-0.5">
            {isTeacher ? "Teacher Portal" : "Student Portal"}
          </p>
        </div>
      </div>

      <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
        {nav.map(({ href, icon: Icon, label }) => {
          const active = location === href || location.startsWith(href + "/");
          return (
            <Link key={href} href={href} onClick={() => setMobileOpen(false)}>
              <div className={cn(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors cursor-pointer",
                active
                  ? "bg-sidebar-primary text-sidebar-primary-foreground"
                  : "text-sidebar-foreground/70 hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
              )}>
                <Icon className="h-4 w-4 flex-shrink-0" />
                {label}
              </div>
            </Link>
          );
        })}
      </nav>

      <div className="p-3 border-t border-sidebar-border">
        <div className="flex items-center gap-3 px-2 py-2">
          <UserButton afterSignOutUrl="/" />
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-sidebar-foreground truncate">{displayName}</p>
            <p className="text-xs text-sidebar-foreground/50 truncate capitalize">{profile?.role || "student"}</p>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex h-screen bg-background overflow-hidden">
      {/* Desktop sidebar */}
      <aside className="hidden md:flex w-60 flex-col bg-sidebar flex-shrink-0 border-r border-sidebar-border">
        <Sidebar />
      </aside>

      {/* Mobile sidebar */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <div className="absolute inset-0 bg-black/50" onClick={() => setMobileOpen(false)} />
          <aside className="absolute left-0 top-0 bottom-0 w-60 bg-sidebar flex flex-col shadow-2xl">
            <Sidebar />
          </aside>
        </div>
      )}

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Mobile header */}
        <div className="md:hidden flex items-center gap-3 px-4 py-3 bg-sidebar border-b border-sidebar-border">
          <button onClick={() => setMobileOpen(true)} className="text-sidebar-foreground">
            <Menu className="h-5 w-5" />
          </button>
          <span className="text-sidebar-foreground font-bold">StudyGap AI</span>
        </div>

        <main className="flex-1 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
