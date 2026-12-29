import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BookOpen,
  Calculator,
  ClipboardCheck,
  FileCheck2,
  GraduationCap,
  Lightbulb,
  Sparkles,
} from "lucide-react";
import { Button, Card } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";

export default function LandingPage() {
  const { user } = useAuth();
  const dashboardPath = user ? (user.role === "admin" ? "/admin" : "/student") : "/login";

  const features = [
    {
      icon: Calculator,
      title: "Quantitative Aptitude",
      desc: "Structured concepts, formulas, shortcuts, solved examples, interactive practice, and homework drills.",
    },
    {
      icon: Lightbulb,
      title: "Logical Reasoning",
      desc: "Step-by-step pattern methods, syllogism rules, coding-decoding, and analytical problem sets.",
    },
    {
      icon: BookOpen,
      title: "Verbal Ability",
      desc: "Grammar precision, contextual vocabulary, comprehension techniques, and sentence correction.",
    },
    {
      icon: ClipboardCheck,
      title: "Independent Assessments",
      desc: "Randomized timed tests across 300+ bank questions plus full Combined placement simulations.",
    },
  ];

  return (
    <div className="min-h-screen bg-[#070b19] text-slate-100">
      <header className="border-b border-slate-800/80 bg-[#0c1326]/80 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-500 text-white">
              <GraduationCap className="h-5 w-5" />
            </div>
            <span className="font-bold tracking-tight text-white">
              Student Skill Development Platform (SSDP)
            </span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/register">
              <Button variant="ghost" size="sm">
                Register
              </Button>
            </Link>
            <Link to={dashboardPath}>
              <Button size="sm">
                {user ? "Open Dashboard" : "Sign In"} <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-16">
        <div className="text-center">
          <span className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-4 py-1.5 text-xs font-medium text-indigo-300">
            <Sparkles className="h-3.5 w-3.5" /> Degree Placement Preparation & Aptitude Platform
          </span>
          <h1 className="mx-auto mt-6 max-w-3xl text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
            Master Aptitude, Reasoning &{" "}
            <span className="bg-gradient-to-r from-indigo-400 to-cyan-400 bg-clip-text text-transparent">
              Verbal Readiness on SSDP
            </span>
          </h1>
          <p className="mx-auto mt-4 max-w-2xl text-base text-slate-400">
            Separate guided learning modules with solved examples, practice MCQs, and homework—paired
            with independent timed assessments and downloadable PDF progress reports.
          </p>
          <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
            <Link to={dashboardPath}>
              <Button size="lg">
                Launch SSDP <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to="/register">
              <Button variant="secondary" size="lg">
                Create Student Account
              </Button>
            </Link>
          </div>
        </div>

        <div className="mt-16 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {features.map((f) => {
            const Icon = f.icon;
            return (
              <Card key={f.title} className="p-6">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500/15 text-indigo-400">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 text-base font-semibold text-white">{f.title}</h3>
                <p className="mt-2 text-sm text-slate-400">{f.desc}</p>
              </Card>
            );
          })}
        </div>

        <Card className="mt-12 p-6 sm:p-8">
          <div className="flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-center">
            <div>
              <h2 className="flex items-center gap-2 text-lg font-semibold text-white">
                <FileCheck2 className="h-5 w-5 text-cyan-400" /> Official PDF Progress Transcripts
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                Track Quantitative Aptitude, Logical Reasoning, Verbal Ability, homework, and independent assessment scores in one verified report.
              </p>
            </div>
            <Link to="/login">
              <Button variant="secondary">
                <Award className="h-4 w-4" /> Sign In to SSDP
              </Button>
            </Link>
          </div>
        </Card>
      </main>
    </div>
  );
}
