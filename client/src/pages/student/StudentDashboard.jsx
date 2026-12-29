import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BookOpen,
  Calculator,
  CheckCircle2,
  ClipboardCheck,
  Flame,
  Lightbulb,
  Sparkles,
  Target,
  TrendingUp,
  Zap,
} from "lucide-react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Badge, Button, Card, Spinner, StatCard } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api from "../../services/api";

export default function StudentDashboard() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/progress/me")
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner label="Loading SSDP student workspace..." />;

  const metrics = data?.metrics || {};
  const sectionStats = metrics.section_stats || [];
  const weekly = data?.weekly_engagement || [];
  const hasWeeklyActivity = weekly.some((w) => w.actions > 0 || w.points > 0);
  const recentActivity = data?.recent_activity || [];
  const assessmentsTaken = metrics.assessments_taken ?? 0;

  const firstName = user?.full_name?.split(" ")[0] || user?.full_name || "Student";

  const learningCards = [
    {
      section: "Quantitative Aptitude",
      icon: Calculator,
      bannerCls: "bg-violet-100 text-violet-700 dark:bg-violet-950/60 dark:text-violet-400",
    },
    {
      section: "Logical Reasoning",
      icon: Lightbulb,
      bannerCls: "bg-emerald-100 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-400",
    },
    {
      section: "Verbal Ability",
      icon: BookOpen,
      bannerCls: "bg-amber-100 text-amber-700 dark:bg-amber-950/50 dark:text-amber-400",
    },
  ];

  return (
    <div className="space-y-6">
      {/* B. Welcome Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-violet-600 via-purple-600 to-indigo-600 p-6 text-white shadow-xl shadow-violet-900/20 sm:p-8">
        <div className="relative z-10 flex flex-col justify-between gap-6 sm:flex-row sm:items-center">
          <div className="max-w-xl space-y-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-[11px] font-semibold uppercase tracking-wider backdrop-blur-sm">
              <Sparkles className="h-3 w-3" /> Your Learning Journey
            </span>
            <h2 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
              Ready to level up, {firstName}?
            </h2>
            <p className="text-sm text-violet-100">
              Build practical skills, strengthen your confidence, and make progress one lesson at a time.
            </p>
            <div className="pt-2">
              <Link to="/student/modules">
                <button className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-xs font-bold text-violet-700 shadow-md transition hover:bg-violet-50">
                  Continue Learning <ArrowRight className="h-4 w-4" />
                </button>
              </Link>
            </div>
          </div>
          <div className="hidden h-24 w-24 shrink-0 items-center justify-center rounded-full border-4 border-white/25 bg-white/10 sm:flex">
            <CheckCircle2 className="h-10 w-10 text-white" />
          </div>
        </div>
      </div>

      {/* C. Baseline Assessment Notification (updates dynamically) */}
      <Card className="border-amber-300/80 bg-amber-50/70 p-4 dark:border-amber-500/40 dark:bg-amber-950/20">
        <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-300">
              <Target className="h-5 w-5" />
            </div>
            <div>
              {assessmentsTaken === 0 ? (
                <>
                  <p className="text-sm font-bold text-slate-900 dark:text-white">
                    Your baseline assessment is waiting.
                  </p>
                  <p className="text-xs text-slate-600 dark:text-slate-300">
                    Complete it to help personalize your learning recommendations.
                  </p>
                </>
              ) : (
                <>
                  <p className="text-sm font-bold text-slate-900 dark:text-white">
                    Baseline & Weekly Assessments Active ({assessmentsTaken} completed)
                  </p>
                  <p className="text-xs text-slate-600 dark:text-slate-300">
                    Your current assessment average is {metrics.assessment_score ?? 0}%. Take another test or explore AI Skills Lab.
                  </p>
                </>
              )}
            </div>
          </div>
          <Link to="/student/assessments">
            <button className="inline-flex items-center gap-1.5 rounded-xl bg-amber-500 px-4 py-2 text-xs font-bold text-white shadow-sm hover:bg-amber-400">
              {assessmentsTaken === 0 ? "Start Assessment" : "Open Assessments"} <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </Link>
        </div>
      </Card>

      {/* D. Student Statistics (4 cards from actual DB) */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Overall Skill Score"
          value={`${metrics.assessment_score ?? 0}%`}
          subtitle="Based on your assessments"
          icon={TrendingUp}
          accent="indigo"
        />
        <StatCard
          title="Learning Streak"
          value={`${user?.streak_days ?? 1} days`}
          subtitle="Keep your momentum going"
          icon={Flame}
          accent="amber"
        />
        <StatCard
          title="Skill Points"
          value={user?.points ?? 0}
          subtitle="Earned as you learn"
          icon={Zap}
          accent="emerald"
        />
        <StatCard
          title="Modules Completed"
          value={`${metrics.completed_modules ?? 0}/${metrics.total_modules ?? 42}`}
          subtitle={`Overall progress: ${metrics.overall_progress ?? 0}%`}
          icon={BookOpen}
          accent="cyan"
        />
      </div>

      {/* E. Your Learning Path (3 Major Cards) */}
      <div className="space-y-3">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-wider text-violet-600 dark:text-indigo-400">
            Your Learning Path
          </p>
          <h3 className="text-lg font-bold text-slate-900 dark:text-white">Explore your skills</h3>
        </div>
        <div className="grid gap-5 md:grid-cols-3">
          {learningCards.map((item) => {
            const Icon = item.icon;
            const sec = sectionStats.find((s) => s.section === item.section) || {};
            const pct = sec.learning_progress ?? 0;
            const assessAvg = sec.assessment_score ?? 0;
            return (
              <Card key={item.section} className="p-5 space-y-4">
                <div className={`flex h-20 items-center justify-center rounded-xl ${item.bannerCls}`}>
                  <Icon className="h-7 w-7" />
                </div>
                <div>
                  <h4 className="text-base font-bold text-slate-900 dark:text-white">{item.section}</h4>
                  <div className="mt-1 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
                    <span>Learning: {pct}% ({sec.completed_modules ?? 0}/{sec.total_modules ?? 0})</span>
                    <span>Score: {assessAvg > 0 ? `${assessAvg}%` : "—"}</span>
                  </div>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-violet-100 dark:bg-slate-800">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-violet-600 to-purple-500"
                    style={{ width: `${pct}%` }}
                  />
                </div>
                <Link to={`/student/modules?section=${encodeURIComponent(item.section)}`} className="block">
                  <Button size="sm" className="w-full">
                    Start Learning <ArrowRight className="h-3.5 w-3.5" />
                  </Button>
                </Link>
              </Card>
            );
          })}
        </div>
      </div>

      {/* F. Weekly Performance + G. AI Skills Lab Preview */}
      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="p-6 lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-wider text-violet-600 dark:text-indigo-400">
                Your Activity
              </p>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">Weekly Performance</h3>
            </div>
            <Link to="/student/progress" className="text-xs font-semibold text-violet-600 hover:underline dark:text-indigo-400">
              Full Analytics →
            </Link>
          </div>

          {!hasWeeklyActivity ? (
            <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-slate-200 bg-slate-50/70 py-12 text-center dark:border-slate-800 dark:bg-[#070b19]/60">
              <BookOpen className="h-7 w-7 text-violet-500" />
              <p className="mt-2 text-sm font-semibold text-slate-900 dark:text-white">
                Your weekly activity will appear here
              </p>
              <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                Complete a lesson, practice quiz, homework, or assessment to start building your activity history.
              </p>
            </div>
          ) : (
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={weekly}>
                  <XAxis dataKey="day" stroke="#64748b" fontSize={12} />
                  <YAxis stroke="#64748b" fontSize={12} />
                  <Tooltip />
                  <Bar name="Skill Points" dataKey="points" fill="#7c3aed" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </Card>

        <Card className="flex flex-col justify-between bg-gradient-to-br from-[#2e1065] to-[#4c1d95] p-6 text-white dark:from-[#17123b] dark:to-[#0c1326] dark:border-violet-500/30">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-500 text-white">
                <Lightbulb className="h-5 w-5" />
              </div>
              <h3 className="text-base font-bold">AI Skills Lab</h3>
            </div>
            <p className="text-sm font-semibold text-violet-100">Personalized Practice</p>
            <p className="text-xs leading-relaxed text-violet-200/90">
              Explore personalized learning recommendations and focused practice to improve your skills.
            </p>
          </div>
          <Link to="/student/ai-lab" className="mt-6 block">
            <button className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-purple-500 py-2.5 text-xs font-bold text-white shadow-lg transition hover:from-violet-400 hover:to-purple-400">
              Start Practice <ArrowRight className="h-4 w-4" />
            </button>
          </Link>
        </Card>
      </div>

      {/* H. Recent Achievements */}
      <Card className="p-6 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="flex items-center gap-2 text-base font-bold text-slate-900 dark:text-white">
            <Award className="h-4 w-4 text-amber-500" /> Recent Achievements
          </h3>
          <Link to="/student/progress" className="text-xs font-semibold text-violet-600 hover:underline dark:text-indigo-400">
            My Progress →
          </Link>
        </div>
        {recentActivity.length === 0 ? (
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Complete modules, practice quizzes, or assessments to unlock skill milestones.
          </p>
        ) : (
          <div className="grid gap-2.5 sm:grid-cols-2">
            {recentActivity.slice(0, 4).map((item) => (
              <div
                key={item.id}
                className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50/70 px-4 py-3 text-xs dark:border-slate-800 dark:bg-[#070b19]/70"
              >
                <span className="font-medium text-slate-800 dark:text-slate-200">{item.reason}</span>
                <Badge tone="emerald">+{item.points} pts</Badge>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
