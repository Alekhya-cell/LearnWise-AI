import { Switch, Route, Router as WouterRouter, useLocation, Redirect } from "wouter";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import {
  ClerkProvider,
  SignedIn,
  SignedOut,
  SignIn,
  useAuth,
} from "@clerk/clerk-react";
import { useEffect } from "react";
import { setTokenProvider } from "@/lib/api";
import { useProfile } from "@/hooks/useProfile";
import Layout from "@/components/Layout";
import NotFound from "@/pages/not-found";
import OnboardingPage from "@/pages/OnboardingPage";
import StudentDashboard from "@/pages/StudentDashboard";
import QuizzesPage from "@/pages/QuizzesPage";
import QuizTakePage from "@/pages/QuizTakePage";
import LearningGapsPage from "@/pages/LearningGapsPage";
import ChatPage from "@/pages/ChatPage";
import ProgressPage from "@/pages/ProgressPage";
import TeacherDashboard from "@/pages/TeacherDashboard";
import StudentsPage from "@/pages/StudentsPage";
import AnalyticsPage from "@/pages/AnalyticsPage";
import FlashcardsPage from "@/pages/FlashcardsPage";

const PUBLISHABLE_KEY = import.meta.env.VITE_CLERK_PUBLISHABLE_KEY as string;

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { staleTime: 30_000, retry: 1 },
  },
});

function TokenInjector() {
  const { getToken } = useAuth();
  useEffect(() => {
    setTokenProvider(() => getToken());
  }, [getToken]);
  return null;
}

function HomeRedirect() {
  const { data: profile } = useProfile();
  return <Redirect to={profile?.role === "teacher" ? "/teacher" : "/dashboard"} />;
}

function AppRouter() {
  const { data: profile, isLoading } = useProfile();
  const [, navigate] = useLocation();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="flex flex-col items-center gap-3">
          <div className="h-8 w-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
          <p className="text-sm text-muted-foreground">Loading your profile...</p>
        </div>
      </div>
    );
  }

  // New users need onboarding — detected if no firstName set
  const needsOnboarding = !profile?.firstName;

  if (needsOnboarding) {
    return (
      <OnboardingPage
        onComplete={() => {
          queryClient.invalidateQueries({ queryKey: ["profile"] });
          const isTeacher = profile?.role === "teacher";
          navigate(isTeacher ? "/teacher" : "/dashboard");
        }}
      />
    );
  }

  return (
    <Layout profile={profile}>
      <Switch>
        <Route path="/" component={HomeRedirect} />
        <Route path="/dashboard" component={StudentDashboard} />
        <Route path="/quizzes" component={QuizzesPage} />
        <Route path="/quiz/:id" component={QuizTakePage} />
        <Route path="/gaps" component={LearningGapsPage} />
        <Route path="/chat" component={ChatPage} />
        <Route path="/progress" component={ProgressPage} />
        <Route path="/flashcards" component={FlashcardsPage} />
        <Route path="/teacher" component={TeacherDashboard} />
        <Route path="/teacher/students" component={StudentsPage} />
        <Route path="/teacher/analytics" component={AnalyticsPage} />
        <Route component={NotFound} />
      </Switch>
    </Layout>
  );
}

function AuthGate() {
  return (
    <>
      <SignedIn>
        <TokenInjector />
        <AppRouter />
      </SignedIn>
      <SignedOut>
        <div className="min-h-screen bg-gradient-to-br from-primary/10 via-background to-accent/10 flex items-center justify-center p-4">
          <div className="w-full max-w-md space-y-6">
            <div className="text-center">
              <h1 className="text-4xl font-bold">
                Study<span className="text-primary">Gap</span> AI
              </h1>
              <p className="text-muted-foreground mt-2">
                AI-powered learning gap detection &amp; personalized tutoring
              </p>
            </div>
            <div className="flex justify-center">
              <SignIn routing="hash" />
            </div>
          </div>
        </div>
      </SignedOut>
    </>
  );
}

function App() {
  return (
    <ClerkProvider publishableKey={PUBLISHABLE_KEY}>
      <QueryClientProvider client={queryClient}>
        <TooltipProvider>
          <WouterRouter base={import.meta.env.BASE_URL.replace(/\/$/, "")}>
            <AuthGate />
          </WouterRouter>
          <Toaster />
        </TooltipProvider>
      </QueryClientProvider>
    </ClerkProvider>
  );
}

export default App;
