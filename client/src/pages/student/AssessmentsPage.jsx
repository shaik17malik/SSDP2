import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import {
  AlertTriangle,
  Award,
  BookOpen,
  Calculator,
  ChevronLeft,
  ChevronRight,
  ClipboardCheck,
  Clock,
  Layers,
  Lightbulb,
  Play,
  Target,
} from "lucide-react";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { Badge, Button, Card, Modal, Spinner } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

const CATEGORY_ICONS = {
  "Quantitative Aptitude": Calculator,
  "Logical Reasoning": Lightbulb,
  "Verbal Ability": BookOpen,
  Combined: Layers,
};

function formatClock(totalSeconds) {
  const m = Math.floor(Math.max(0, totalSeconds) / 60);
  const s = Math.max(0, totalSeconds) % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export default function AssessmentsPage() {
  const { refreshMe } = useAuth();
  const [assessments, setAssessments] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  const [session, setSession] = useState(null);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState({});
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [confirmExitOpen, setConfirmExitOpen] = useState(false);
  const [confirmSubmitOpen, setConfirmSubmitOpen] = useState(false);
  const [showReviewAnswers, setShowReviewAnswers] = useState(true);

  const answersRef = useRef(answers);
  answersRef.current = answers;
  const sessionRef = useRef(session);
  sessionRef.current = session;

  const loadHub = async () => {
    setLoading(true);
    try {
      const [aRes, hRes] = await Promise.all([
        api.get("/assessments"),
        api.get("/assessments/attempts/history"),
      ]);
      setAssessments(aRes.data.data.assessments || []);
      setHistory(hRes.data.data.attempts || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHub();
  }, []);

  const submitExam = async (autoSubmitted = false) => {
    const activeSession = sessionRef.current;
    if (!activeSession || submitting) return;
    setSubmitting(true);
    try {
      const elapsed = Math.max(1, activeSession.duration_seconds - secondsLeft);
      const res = await api.post(`/assessments/${activeSession.assessment.id}/submit`, {
        attempt_token: activeSession.attempt_token,
        question_ids: activeSession.questions.map((q) => q.id),
        answers: answersRef.current,
        time_taken_seconds: elapsed,
        auto_submitted: autoSubmitted,
      });
      setResult(res.data.data.attempt);
      setSession(null);
      toast.success(
        autoSubmitted
          ? "Time expired! Your assessment was automatically submitted."
          : "Weekly assessment evaluated and saved!"
      );
      refreshMe();
      loadHub();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  useEffect(() => {
    if (!session) return undefined;
    const timer = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          submitExam(true);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [session?.attempt_token]);

  const startAssessment = async (assessmentId) => {
    setLoading(true);
    try {
      const res = await api.post(`/assessments/${assessmentId}/start`);
      const data = res.data.data;
      setSession(data);
      setAnswers({});
      setCurrentIdx(0);
      setSecondsLeft(data.remaining_seconds ?? data.duration_seconds);
      setResult(null);
      if (data.resumed) {
        toast.success("Resumed your active question set.");
      }
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to start assessment."));
    } finally {
      setLoading(false);
    }
  };

  if (loading && !session) return <Spinner label="Loading Weekly Assessments..." />;

  if (session) {
    const qs = session.questions || [];
    const activeQ = qs[currentIdx];
    const attemptedCount = Object.keys(answers).length;
    const progressPct = Math.round((attemptedCount / qs.length) * 100);

    return (
      <div className="space-y-6">
        <Card className="p-5 flex flex-wrap items-center justify-between gap-4">
          <div>
            <Badge tone="indigo">{session.assessment.category}</Badge>
            <h2 className="mt-1 text-lg font-bold text-slate-900 dark:text-white">{session.assessment.title}</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Attempted: {attemptedCount} / {qs.length} • Unanswered: {qs.length - attemptedCount}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <div
              className={`flex items-center gap-2 rounded-xl border px-4 py-2 font-mono text-base font-bold ${
                secondsLeft <= 60
                  ? "border-rose-300 bg-rose-50 text-rose-700 dark:border-rose-500/60 dark:bg-rose-500/15 dark:text-rose-300"
                  : "border-violet-200 bg-violet-50 text-violet-700 dark:border-cyan-500/40 dark:bg-cyan-500/10 dark:text-cyan-300"
              }`}
            >
              <Clock className="h-4 w-4" /> {formatClock(secondsLeft)}
            </div>
            <Button variant="secondary" size="sm" onClick={() => setConfirmExitOpen(true)}>
              Pause / Exit
            </Button>
            <Button variant="primary" loading={submitting} onClick={() => setConfirmSubmitOpen(true)}>
              Submit Test
            </Button>
          </div>
        </Card>

        <Modal open={confirmExitOpen} onClose={() => setConfirmExitOpen(false)} title="Pause & Exit Assessment?" maxWidth="max-w-md">
          <div className="space-y-4 text-sm text-slate-700 dark:text-slate-300">
            <p>
              Your current question set and attempt are preserved on the server. When you return, you can resume the exact same questions while timer remains.
            </p>
            <div className="flex justify-end gap-2">
              <Button variant="secondary" size="sm" onClick={() => setConfirmExitOpen(false)}>Continue Test</Button>
              <Button
                variant="danger"
                size="sm"
                onClick={() => {
                  setConfirmExitOpen(false);
                  setSession(null);
                }}
              >
                Exit to Assessments
              </Button>
            </div>
          </div>
        </Modal>

        <Modal open={confirmSubmitOpen} onClose={() => setConfirmSubmitOpen(false)} title="Confirm Final Submission" maxWidth="max-w-md">
          <div className="space-y-4 text-sm text-slate-700 dark:text-slate-300">
            <p>
              You have attempted <strong>{attemptedCount}</strong> of <strong>{qs.length}</strong> questions ({qs.length - attemptedCount} unanswered). Submit now for automatic grading?
            </p>
            <div className="flex justify-end gap-2">
              <Button variant="secondary" size="sm" onClick={() => setConfirmSubmitOpen(false)}>Review Questions</Button>
              <Button
                variant="success"
                size="sm"
                loading={submitting}
                onClick={() => {
                  setConfirmSubmitOpen(false);
                  submitExam(false);
                }}
              >
                Confirm & Submit
              </Button>
            </div>
          </div>
        </Modal>

        <div className="h-2 w-full overflow-hidden rounded-full bg-violet-100 dark:bg-slate-800">
          <div
            className="h-full rounded-full bg-gradient-to-r from-violet-600 to-purple-500 transition-all"
            style={{ width: `${progressPct}%` }}
          />
        </div>

        <div className="grid gap-6 lg:grid-cols-4">
          <Card className="p-4 h-fit space-y-3">
            <p className="text-xs font-semibold uppercase text-slate-500 dark:text-slate-400">Question Navigator</p>
            <div className="grid grid-cols-5 gap-2">
              {qs.map((q, idx) => {
                const answered = answers[q.id] !== undefined;
                return (
                  <button
                    key={q.id}
                    type="button"
                    onClick={() => setCurrentIdx(idx)}
                    className={`h-9 rounded-lg text-xs font-semibold transition ${
                      idx === currentIdx
                        ? "bg-violet-600 text-white ring-2 ring-purple-300"
                        : answered
                        ? "bg-emerald-100 text-emerald-700 border border-emerald-300 dark:bg-emerald-500/20 dark:text-emerald-300 dark:border-emerald-500/40"
                        : "bg-slate-50 text-slate-600 border border-slate-200 dark:bg-[#070b19] dark:text-slate-400 dark:border-slate-800"
                    }`}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>
          </Card>

          {activeQ && (
            <Card className="p-6 lg:col-span-3 space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Badge tone="indigo">{activeQ.section}</Badge>
                  <Badge tone="slate">{activeQ.module_name}</Badge>
                  <Badge tone={activeQ.difficulty === "Advanced" ? "rose" : activeQ.difficulty === "Intermediate" ? "amber" : "emerald"}>
                    {activeQ.difficulty}
                  </Badge>
                </div>
                <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
                  Question {currentIdx + 1} of {qs.length} ({activeQ.marks} mark{activeQ.marks > 1 ? "s" : ""})
                </span>
              </div>

              <p className="text-base font-medium leading-relaxed text-slate-900 dark:text-white">{activeQ.question_text}</p>

              <div className="space-y-2.5">
                {activeQ.options.map((opt, optIdx) => {
                  const picked = answers[activeQ.id] === optIdx;
                  return (
                    <label
                      key={optIdx}
                      className={`flex cursor-pointer items-center gap-3 rounded-xl border p-3.5 text-sm transition ${
                        picked
                          ? "border-violet-600 bg-violet-50 text-slate-900 dark:border-indigo-500 dark:bg-indigo-500/15 dark:text-white"
                          : "border-slate-200 bg-white text-slate-700 hover:border-violet-300 dark:border-slate-800 dark:bg-[#070b19]/70 dark:text-slate-300"
                      }`}
                    >
                      <input
                        type="radio"
                        name={activeQ.id}
                        checked={picked}
                        onChange={() => setAnswers((p) => ({ ...p, [activeQ.id]: optIdx }))}
                        className="accent-violet-600"
                      />
                      <span>
                        <strong>{String.fromCharCode(65 + optIdx)}.</strong> {opt}
                      </span>
                    </label>
                  );
                })}
              </div>

              <div className="flex items-center justify-between border-t border-slate-200 pt-4 dark:border-slate-800">
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  disabled={currentIdx === 0}
                  onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                >
                  <ChevronLeft className="h-4 w-4" /> Previous
                </Button>
                {currentIdx < qs.length - 1 ? (
                  <Button type="button" size="sm" onClick={() => setCurrentIdx((i) => Math.min(qs.length - 1, i + 1))}>
                    Next <ChevronRight className="h-4 w-4" />
                  </Button>
                ) : (
                  <Button type="button" variant="success" size="sm" loading={submitting} onClick={() => submitExam(false)}>
                    Finish & Submit Assessment
                  </Button>
                )}
              </div>
            </Card>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageBreadcrumb items={[{ label: "Weekly Assessments" }]} />
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Weekly Assessments</h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Unique randomized 30-question tests (10 Easy, 10 Intermediate, 10 Advanced) per student attempt—independent of module practice.
        </p>
      </div>

      <div className="grid gap-5 md:grid-cols-2">
        {assessments.map((a) => {
          const Icon = CATEGORY_ICONS[a.category] || ClipboardCheck;
          return (
            <Card key={a.id} className="flex flex-col justify-between p-6 space-y-4">
              <div className="space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2.5">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-100 text-violet-600 dark:bg-indigo-500/15 dark:text-indigo-400">
                      <Icon className="h-5 w-5" />
                    </div>
                    <Badge tone="indigo">{a.week_label || "Current Week"}</Badge>
                  </div>
                  <Badge tone={a.status === "completed" ? "emerald" : a.status === "in_progress" ? "amber" : "slate"}>
                    {a.status === "in_progress" ? "In Progress" : a.status === "completed" ? "Completed" : "Pending"}
                  </Badge>
                </div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white">{a.title}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-400">{a.description}</p>
                <div className="flex flex-wrap gap-3 text-xs text-slate-500 dark:text-slate-300 pt-1">
                  <span>{a.question_count} Questions</span>
                  <span>•</span>
                  <span>{a.duration_minutes} mins</span>
                  <span>•</span>
                  <span>Max {a.total_marks} marks</span>
                  {a.due_date && (
                    <>
                      <span>•</span>
                      <span>Due: {a.due_date}</span>
                    </>
                  )}
                </div>
              </div>

              {a.latest_accuracy !== null && (
                <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-3.5 py-2.5 text-xs text-emerald-700 dark:border-emerald-500/30 dark:bg-emerald-500/10 dark:text-emerald-300">
                  Latest Score: <strong>{a.latest_score}</strong> ({a.latest_accuracy}% • {a.attempts_count} attempt{a.attempts_count === 1 ? "" : "s"})
                </div>
              )}

              <Button onClick={() => startAssessment(a.id)}>
                <Play className="h-4 w-4" /> {a.status === "in_progress" ? "Resume Assessment" : "Start Assessment"}
              </Button>
            </Card>
          );
        })}
      </div>

      {result && (
        <Card className="p-6 space-y-5 border-violet-300 dark:border-indigo-500/40">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-4 dark:border-slate-800">
            <div>
              <Badge tone="emerald">{result.performance_level || "Result"}</Badge>
              <h3 className="mt-1.5 text-xl font-bold text-slate-900 dark:text-white">{result.assessment_title}</h3>
              {result.auto_submitted && (
                <p className="mt-1 flex items-center gap-1 text-xs text-amber-600 dark:text-amber-300">
                  <AlertTriangle className="h-3.5 w-3.5" /> Auto-submitted when timer expired
                </p>
              )}
            </div>
            <div className="text-right">
              <p className="text-3xl font-extrabold text-violet-700 dark:text-cyan-300">{result.accuracy_percent}%</p>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Marks: {result.marks_obtained} / {result.total_marks} • Time: {formatClock(result.time_taken_seconds)}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 sm:grid-cols-6">
            {[
              ["Total Questions", result.total_questions],
              ["Attempted", result.attempted_count],
              ["Correct", result.correct_count],
              ["Incorrect", result.incorrect_count],
              ["Unanswered", result.unanswered_count],
              ["Total Marks", `${result.marks_obtained}/${result.total_marks}`],
            ].map(([lbl, val]) => (
              <div key={lbl} className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-center dark:border-slate-800 dark:bg-[#070b19]/70">
                <p className="text-[11px] text-slate-500 dark:text-slate-400">{lbl}</p>
                <p className="mt-1 text-lg font-bold text-slate-900 dark:text-white">{val}</p>
              </div>
            ))}
          </div>

          {(result.weak_areas || []).length > 0 && (
            <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 dark:border-amber-500/30 dark:bg-amber-500/10">
              <p className="flex items-center gap-1.5 text-xs font-semibold text-amber-800 dark:text-amber-300">
                <Target className="h-4 w-4" /> Weak Areas & Recommended Modules to Revise
              </p>
              <div className="mt-2 flex flex-wrap gap-2">
                {result.weak_areas.map((w) => (
                  <Link key={w} to="/student/modules">
                    <Badge tone="amber">{w} → Revise</Badge>
                  </Link>
                ))}
              </div>
            </div>
          )}

          <div className="space-y-3">
            <h4 className="text-sm font-semibold text-slate-900 dark:text-white">Answers & Explanations</h4>
            {(result.question_results || []).map((qr, idx) => (
              <div
                key={qr.question_id}
                className={`rounded-xl border p-4 text-xs ${
                  qr.is_correct
                    ? "border-emerald-200 bg-emerald-50/70 dark:border-emerald-500/30 dark:bg-emerald-500/5"
                    : "border-rose-200 bg-rose-50/70 dark:border-rose-500/30 dark:bg-rose-500/5"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-semibold text-slate-900 dark:text-white">
                    Q{idx + 1}. {qr.question_text}
                  </span>
                  <Badge tone={qr.is_correct ? "emerald" : "rose"}>
                    {qr.is_correct ? `+${qr.marks} Mark(s)` : "0 Marks"}
                  </Badge>
                </div>
                <p className="mt-2 text-slate-700 dark:text-slate-300">
                  Selected:{" "}
                  <strong>
                    {qr.selected_index !== null && qr.selected_index !== undefined
                      ? `${String.fromCharCode(65 + qr.selected_index)}. ${qr.options[qr.selected_index]}`
                      : "Unanswered"}
                  </strong>{" "}
                  • Correct:{" "}
                  <strong className="text-emerald-700 dark:text-emerald-400">
                    {String.fromCharCode(65 + qr.correct_index)}. {qr.options[qr.correct_index]}
                  </strong>
                </p>
                <p className="mt-1.5 text-violet-700 dark:text-indigo-200">{qr.explanation}</p>
              </div>
            ))}
          </div>
        </Card>
      )}

      {history.length > 0 && (
        <Card className="p-6 space-y-3">
          <h3 className="flex items-center gap-2 text-base font-bold text-slate-900 dark:text-white">
            <Award className="h-4 w-4 text-amber-500" /> Assessment History
          </h3>
          <div className="space-y-2">
            {history.slice(0, 8).map((h) => (
              <div
                key={h.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50/70 px-4 py-3 text-xs dark:border-slate-800 dark:bg-[#070b19]/70"
              >
                <div>
                  <p className="font-semibold text-slate-900 dark:text-white">{h.assessment_title}</p>
                  <p className="text-slate-500 dark:text-slate-400">
                    {h.correct_count}/{h.total_questions} correct • Time {formatClock(h.time_taken_seconds)}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone="indigo">{h.marks_obtained}/{h.total_marks} marks</Badge>
                  <Badge tone={h.accuracy_percent >= 70 ? "emerald" : "amber"}>{h.accuracy_percent}%</Badge>
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
