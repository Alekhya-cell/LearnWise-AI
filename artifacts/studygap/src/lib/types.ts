export interface User {
  id: number;
  clerkId: string;
  email: string;
  firstName?: string;
  lastName?: string;
  role: "student" | "teacher" | "admin";
  grade?: string;
  school?: string;
  avatarUrl?: string;
  createdAt: string;
}

export interface Subject {
  id: number;
  name: string;
  description?: string;
  icon?: string;
  color?: string;
}

export interface Question {
  id: number;
  text: string;
  options: string[];
  correctAnswer: number;
  explanation?: string;
  concept?: string;
  difficulty: string;
}

export interface Quiz {
  id: number;
  title: string;
  description?: string;
  subjectId: number;
  subjectName: string;
  difficulty: string;
  questionCount: number;
  timeLimit?: number;
  isAiGenerated: boolean;
  questions?: Question[];
  createdAt: string;
}

export interface QuizResult {
  id: number;
  quizId: number;
  quizTitle: string;
  subjectName: string;
  score: number;
  totalQuestions: number;
  correctAnswers: number;
  timeTaken?: number;
  answers: number[];
  weakConcepts: string[];
  aiAnalysis?: string;
  completedAt: string;
}

export interface LearningGap {
  id: number;
  subjectId: number;
  subjectName: string;
  concept: string;
  severity: "high" | "medium" | "low";
  description?: string;
  recommendations: string[];
  occurrences: number;
  resolved: boolean;
  detectedAt: string;
}

export interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  subjectContext?: string;
  createdAt: string;
}

export interface StudentDashboard {
  totalQuizzes: number;
  averageScore: number;
  activeGaps: number;
  streak: number;
  recentResults: QuizResult[];
  topGaps: LearningGap[];
  subjectProgress: SubjectProgress[];
  weeklyProgress: ProgressEntry[];
}

export interface SubjectProgress {
  subjectId: number;
  subjectName: string;
  averageScore: number;
  quizCount: number;
  gaps: number;
  trend: string;
}

export interface ProgressEntry {
  date: string;
  score: number;
  quizCount: number;
}

export interface TeacherDashboard {
  totalStudents: number;
  totalQuizzes: number;
  classAverageScore: number;
  activeGaps: number;
  recentActivity: Activity[];
  subjectBreakdown: SubjectBreakdown[];
  topStudents: StudentSummary[];
  atRiskStudents: StudentSummary[];
}

export interface Activity {
  id: number;
  type: string;
  description: string;
  studentName?: string;
  score?: number;
  createdAt: string;
}

export interface SubjectBreakdown {
  subjectId: number;
  subjectName: string;
  averageScore: number;
  studentCount: number;
  quizCount: number;
  gapCount: number;
}

export interface StudentSummary {
  id: number;
  email: string;
  firstName?: string;
  lastName?: string;
  grade?: string;
  averageScore: number;
  totalQuizzes: number;
  activeGaps: number;
  lastActive?: string;
}

export interface Progress {
  entries: ProgressEntry[];
  averageScore: number;
  totalQuizzes: number;
  improvement: number;
  streak: number;
}
