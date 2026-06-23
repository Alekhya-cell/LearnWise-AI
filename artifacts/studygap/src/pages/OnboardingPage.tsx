import { useState } from "react";
import { useUpdateProfile } from "@/hooks/useProfile";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { BookOpen, GraduationCap, Users } from "lucide-react";
import { cn } from "@/lib/utils";
import { useToast } from "@/hooks/use-toast";

interface OnboardingPageProps {
  onComplete: () => void;
}

export default function OnboardingPage({ onComplete }: OnboardingPageProps) {
  const update = useUpdateProfile();
  const { toast } = useToast();
  const [role, setRole] = useState<"student" | "teacher">("student");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [grade, setGrade] = useState("");
  const [step, setStep] = useState(1);

  const handleSubmit = async () => {
    try {
      await update.mutateAsync({ role, firstName, lastName, grade: grade || undefined });
      onComplete();
    } catch (e: any) {
      toast({ title: "Setup failed", description: e.message, variant: "destructive" });
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary/10 via-background to-accent/10 flex items-center justify-center p-4">
      <div className="w-full max-w-lg">
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 mb-4">
            <BookOpen className="h-8 w-8 text-primary" />
            <span className="text-3xl font-bold">StudyGap AI</span>
          </div>
          <p className="text-muted-foreground">Let's set up your account</p>
        </div>

        {step === 1 && (
          <Card>
            <CardHeader>
              <CardTitle>I am a...</CardTitle>
              <CardDescription>Choose your role to personalize your experience</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <button
                  onClick={() => setRole("student")}
                  className={cn(
                    "flex flex-col items-center gap-3 p-6 rounded-xl border-2 transition-all",
                    role === "student" ? "border-primary bg-primary/10" : "border-border hover:border-primary/50"
                  )}
                >
                  <GraduationCap className={cn("h-10 w-10", role === "student" ? "text-primary" : "text-muted-foreground")} />
                  <div>
                    <p className="font-semibold">Student</p>
                    <p className="text-xs text-muted-foreground mt-1">Take quizzes, track progress, get AI help</p>
                  </div>
                </button>
                <button
                  onClick={() => setRole("teacher")}
                  className={cn(
                    "flex flex-col items-center gap-3 p-6 rounded-xl border-2 transition-all",
                    role === "teacher" ? "border-primary bg-primary/10" : "border-border hover:border-primary/50"
                  )}
                >
                  <Users className={cn("h-10 w-10", role === "teacher" ? "text-primary" : "text-muted-foreground")} />
                  <div>
                    <p className="font-semibold">Teacher</p>
                    <p className="text-xs text-muted-foreground mt-1">Monitor students, view analytics</p>
                  </div>
                </button>
              </div>
              <Button className="w-full" onClick={() => setStep(2)}>
                Continue
              </Button>
            </CardContent>
          </Card>
        )}

        {step === 2 && (
          <Card>
            <CardHeader>
              <CardTitle>Tell us about yourself</CardTitle>
              <CardDescription>Help us personalize your experience</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label>First Name</Label>
                  <Input className="mt-1" value={firstName} onChange={e => setFirstName(e.target.value)} placeholder="John" />
                </div>
                <div>
                  <Label>Last Name</Label>
                  <Input className="mt-1" value={lastName} onChange={e => setLastName(e.target.value)} placeholder="Doe" />
                </div>
              </div>
              {role === "student" && (
                <div>
                  <Label>Grade / Year</Label>
                  <Input className="mt-1" value={grade} onChange={e => setGrade(e.target.value)} placeholder="e.g. 10th Grade, Freshman..." />
                </div>
              )}
              <div className="flex gap-3">
                <Button variant="outline" onClick={() => setStep(1)} className="flex-1">Back</Button>
                <Button
                  onClick={handleSubmit}
                  disabled={update.isPending || !firstName}
                  className="flex-1"
                >
                  {update.isPending ? "Setting up..." : "Get Started 🚀"}
                </Button>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
