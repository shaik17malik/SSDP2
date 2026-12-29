import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import toast from "react-hot-toast";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ClipboardCheck,
  FileText,
  FileUp,
  FunctionSquare,
  HelpCircle,
  LayoutList,
  Lightbulb,
  RotateCcw,
  Send,
  Sparkles,
  Timer,
  XCircle,
} from "lucide-react";
import { Badge, Button, Card, Spinner } from "../../components/ui";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

const TABS = [
  { id: "overview", label: "1. Overview", icon: LayoutList },
  { id: "concepts", label: "2. Learn Concepts", icon: BookOpen },
  { id: "formulas", label: "3. Formulas / Rules", icon: FunctionSquare },
  { id: "examples", label: "4. Solved Examples", icon: Lightbulb },
  { id: "practice", label: "5. Practice Questions", icon: HelpCircle },
  { id: "homework", label: "6. Homework", icon: FileText },
  { id: "assessment", label: "7. Module Assessment", icon: ClipboardCheck },
];

export default function ModuleDetailPage() {
  const { id } = useParams();
  const { refreshMe } = useAuth();
  const [mod, setMod] = useState(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [topicIdx, setTopicIdx] = useState(0);
  const [loading, setLoading] = useState(true);

  // Interactive 1-question-at-a-time practice state
  const [qIdx, setQIdx] = useState(0);
  const [selectedOpt, setSelectedOpt] = useState(null);
  const [checkedCurrent, setCheckedCurrent] = useState(false);
  const [practiceAnswers, setPracticeAnswers] = useState({});
  const [practiceResult, setPracticeResult] = useState(null);
  const [submittingPractice, setSubmittingPractice] = useState(false);

  // Homework state (with 6-minute countdown timer)
  const [hwWritten, setHwWritten] = useState({});
  const [hwObjAnswers, setHwObjAnswers] = useState({});
  const [hwFiles, setHwFiles] = useState({});
  const [submittingHw, setSubmittingHw] = useState(false);
  const [activeHwId, setActiveHwId] = useState(null);
  const [hwTimeLeft, setHwTimeLeft] = useState(360);

  useEffect(() => {
    if (!activeHwId || activeTab !== "homework") return;
    if (hwTimeLeft <= 0) {
      const targetHw = (mod?.homework || []).find((h) => h.id === activeHwId);
      if (targetHw && !targetHw.my_submission && !submittingHw) {
        toast("Time is up! Auto-submitting your 6-minute homework...");
        handleSubmitHomework(targetHw);
      }
      return;
    }
    const t = setTimeout(() => setHwTimeLeft((s) => s - 1), 1000);
    return () => clearTimeout(t);
  }, [activeHwId, hwTimeLeft, activeTab]);

  const loadModule = async () => {
    try {
      const res = await api.get(`/modules/${id}`);
      setMod(res.data.data.module);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadModule();
  }, [id]);

  const recordStudyProgress = async (payload) => {
    try {
      await api.post(`/modules/${id}/progress`, payload);
      await loadModule();
      refreshMe();
    } catch {
      // silent progress sync
    }
  };

  const handleTabChange = (tabId) => {
    setActiveTab(tabId);
    if (tabId === "overview") recordStudyProgress({ viewed_intro: true });
    if (tabId === "formulas") recordStudyProgress({ viewed_formulas: true });
    if (tabId === "examples") recordStudyProgress({ viewed_examples: true });
  };

  const toggleConceptComplete = async (conceptId) => {
    await recordStudyProgress({ completed_concepts: [conceptId], viewed_intro: true });
    toast.success("Topic progress saved!");
  };

  const handleSubmitPracticeAnswer = () => {
    const qs = mod?.practice_questions || [];
    const currentQ = qs[qIdx];
    if (!currentQ || selectedOpt === null) {
      toast.error("Please select an option (A–D) first.");
      return;
    }
    setPracticeAnswers((prev) => ({ ...prev, [currentQ.id]: selectedOpt }));
    setCheckedCurrent(true);
  };

  const handleNextPracticeQuestion = async () => {
    const qs = mod?.practice_questions || [];
    if (qIdx < qs.length - 1) {
      const nextIdx = qIdx + 1;
      setQIdx(nextIdx);
      setSelectedOpt(practiceAnswers[qs[nextIdx].id] ?? null);
      setCheckedCurrent(false);
      return;
    }
    // Final question reached -> submit all to server for evaluation & history
    setSubmittingPractice(true);
    try {
      const res = await api.post(`/modules/${id}/practice`, { answers: practiceAnswers });
      setPracticeResult(res.data.data);
      toast.success(`Practice complete! Score: ${res.data.data.attempt.accuracy_percent}%`);
      await loadModule();
      refreshMe();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmittingPractice(false);
    }
  };

  const retryPractice = () => {
    setQIdx(0);
    setSelectedOpt(null);
    setCheckedCurrent(false);
    setPracticeAnswers({});
    setPracticeResult(null);
  };

  const handleSubmitHomework = async (hw) => {
    setSubmittingHw(true);
    try {
      const fd = new FormData();
      fd.append("written_response", hwWritten[hw.id] || "");
      fd.append("objective_answers_json", JSON.stringify(hwObjAnswers[hw.id] || {}));
      if (hwFiles[hw.id]) fd.append("attachment", hwFiles[hw.id]);
      await api.post(`/homework/${hw.id}/submit`, fd);
      toast.success("Homework submitted!");
      await loadModule();
      refreshMe();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmittingHw(false);
    }
  };

  if (loading) return <Spinner label="Loading module learning workspace..." />;
  if (!mod) return <p className="text-slate-500">Module not found.</p>;

  const prog = mod.progress || {};
  const concepts = mod.concepts || [];
  const activeTopic = concepts[topicIdx];
  const completedConcepts = new Set(prog.completed_concepts || []);
  const practiceQs = mod.practice_questions || [];
  const activePracticeQ = practiceQs[qIdx];

  return (
    <div className="space-y-6">
      <PageBreadcrumb
        items={[
          { label: "Soft Skills Modules", to: "/student/modules" },
          { label: mod.section, to: `/student/modules?section=${encodeURIComponent(mod.section)}` },
          { label: mod.title },
        ]}
        backTo={`/student/modules?section=${encodeURIComponent(mod.section)}`}
        backLabel={`Back to ${mod.section}`}
      />
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          to="/student/modules"
          className="inline-flex items-center gap-2 text-sm font-medium text-violet-600 hover:text-violet-500 dark:text-indigo-400"
        >
          <ArrowLeft className="h-4 w-4" /> Back to Soft Skills Modules
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          <Badge tone="indigo">{mod.section}</Badge>
          <Badge tone="emerald">Progress: {prog.completion_percent ?? 0}%</Badge>
          {prog.practice_completed && (
            <Badge tone="amber">Best Practice: {prog.practice_accuracy ?? 0}%</Badge>
          )}
        </div>
      </div>

      {/* Header + 7 Tabs */}
      <Card className="p-6 space-y-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <Badge>{mod.difficulty}</Badge>
            <span className="text-xs text-slate-500 dark:text-slate-400">{mod.estimated_minutes} mins estimated</span>
          </div>
          <h2 className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">{mod.title}</h2>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{mod.description}</p>
        </div>

        <div className="space-y-1.5">
          <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400">
            <span>Module Completion Progress</span>
            <span className="font-semibold text-violet-600 dark:text-cyan-300">{prog.completion_percent ?? 0}%</span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-violet-100 dark:bg-slate-800">
            <div
              className="h-full rounded-full bg-gradient-to-r from-violet-600 to-purple-500 transition-all"
              style={{ width: `${prog.completion_percent ?? 0}%` }}
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-2 pt-1">
          {TABS.map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                onClick={() => handleTabChange(t.id)}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-2 text-xs font-medium transition ${
                  activeTab === t.id
                    ? "bg-gradient-to-r from-violet-600 to-purple-600 text-white shadow-sm"
                    : "border border-slate-200 bg-slate-50 text-slate-700 hover:border-violet-300 dark:border-slate-800 dark:bg-[#070b19] dark:text-slate-300"
                }`}
              >
                <Icon className="h-3.5 w-3.5" /> {t.label}
              </button>
            );
          })}
        </div>
      </Card>

      {/* TAB 1: Overview */}
      {activeTab === "overview" && (
        <Card className="p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white">Module Overview & Introduction</h3>
            {!prog.viewed_intro && (
              <Button size="sm" variant="secondary" onClick={() => recordStudyProgress({ viewed_intro: true })}>
                Mark Overview Read
              </Button>
            )}
          </div>
          <div className="whitespace-pre-line text-sm leading-relaxed text-slate-700 dark:text-slate-300">
            {mod.introduction || mod.description}
          </div>
          {(mod.learning_objectives || []).length > 0 && (
            <div className="rounded-xl border border-violet-200 bg-violet-50/70 p-4 dark:border-indigo-500/30 dark:bg-indigo-500/10">
              <p className="text-xs font-semibold uppercase text-violet-700 dark:text-indigo-300">Learning Objectives</p>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700 dark:text-slate-200">
                {mod.learning_objectives.map((obj, idx) => (
                  <li key={idx}>{obj}</li>
                ))}
              </ul>
            </div>
          )}
          <div className="flex justify-end">
            <Button size="sm" onClick={() => handleTabChange("concepts")}>
              Start Learning Concepts <ArrowRight className="h-4 w-4" />
            </Button>
          </div>
        </Card>
      )}

      {/* TAB 2: Learn Concepts with Topics Sidebar + Prev/Next Topic */}
      {activeTab === "concepts" && (
        <div className="grid gap-6 lg:grid-cols-3">
          <Card className="p-4 space-y-2 h-fit">
            <p className="px-2 text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Module Topics ({concepts.length})
            </p>
            {concepts.map((c, idx) => {
              const done = completedConcepts.has(c.id);
              return (
                <button
                  key={c.id}
                  onClick={() => setTopicIdx(idx)}
                  className={`flex w-full items-start gap-2.5 rounded-xl p-3 text-left text-xs transition ${
                    idx === topicIdx
                      ? "bg-violet-600 text-white shadow-sm"
                      : "text-slate-700 hover:bg-violet-50 dark:text-slate-300 dark:hover:bg-slate-800/60"
                  }`}
                >
                  <CheckCircle2
                    className={`mt-0.5 h-4 w-4 shrink-0 ${
                      done
                        ? idx === topicIdx
                          ? "text-emerald-200"
                          : "text-emerald-500"
                        : "opacity-40"
                    }`}
                  />
                  <span className="font-medium">{c.title}</span>
                </button>
              );
            })}
          </Card>

          {activeTopic && (
            <Card className="p-6 lg:col-span-2 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="text-lg font-bold text-slate-900 dark:text-white">{activeTopic.title}</h3>
                  {activeTopic.summary && <p className="text-xs text-violet-600 dark:text-cyan-300">{activeTopic.summary}</p>}
                </div>
                <Button
                  size="sm"
                  variant={completedConcepts.has(activeTopic.id) ? "success" : "secondary"}
                  onClick={() => toggleConceptComplete(activeTopic.id)}
                >
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  {completedConcepts.has(activeTopic.id) ? "Topic Completed" : "Mark Topic Done"}
                </Button>
              </div>

              <div className="whitespace-pre-line text-sm leading-relaxed text-slate-700 dark:text-slate-300">
                {activeTopic.explanation}
              </div>

              {activeTopic.example && (
                <div className="rounded-xl border border-violet-200 bg-violet-50/70 p-4 text-xs text-slate-800 dark:border-indigo-500/30 dark:bg-indigo-500/10 dark:text-indigo-100">
                  <strong className="text-violet-700 dark:text-indigo-300">Quick Example: </strong>
                  {activeTopic.example}
                </div>
              )}

              {activeTopic.table_headers?.length > 0 && activeTopic.table_rows?.length > 0 && (
                <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-violet-50 text-slate-700 dark:bg-[#070b19] dark:text-slate-300">
                      <tr>
                        {activeTopic.table_headers.map((h) => (
                          <th key={h} className="px-4 py-2.5 font-semibold">{h}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200 dark:divide-slate-800/70">
                      {activeTopic.table_rows.map((row, rIdx) => (
                        <tr key={rIdx}>
                          {row.map((cell, cIdx) => (
                            <td key={cIdx} className="px-4 py-2 text-slate-700 dark:text-slate-300">{cell}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              <div className="flex items-center justify-between border-t border-slate-200 pt-4 dark:border-slate-800">
                <Button
                  size="sm"
                  variant="secondary"
                  disabled={topicIdx === 0}
                  onClick={() => setTopicIdx((i) => Math.max(0, i - 1))}
                >
                  <ArrowLeft className="h-3.5 w-3.5" /> Previous Topic
                </Button>
                <Button
                  size="sm"
                  disabled={topicIdx >= concepts.length - 1}
                  onClick={() => setTopicIdx((i) => Math.min(concepts.length - 1, i + 1))}
                >
                  Next Topic <ArrowRight className="h-3.5 w-3.5" />
                </Button>
              </div>
            </Card>
          )}
        </div>
      )}

      {/* TAB 3: Formulas / Important Rules */}
      {activeTab === "formulas" && (
        <div className="grid gap-4 md:grid-cols-2">
          {(mod.formulas_and_shortcuts || []).map((f) => (
            <Card key={f.id} className="p-5 space-y-2.5">
              <p className="text-xs font-semibold uppercase tracking-wider text-violet-600 dark:text-indigo-300">{f.title}</p>
              <div className="rounded-xl border border-violet-200 bg-violet-50/70 px-4 py-3 font-mono text-sm text-violet-900 dark:border-slate-800 dark:bg-[#070b19] dark:text-cyan-300">
                {f.formula}
              </div>
              {f.note && <p className="text-xs text-slate-500 dark:text-slate-400">{f.note}</p>}
            </Card>
          ))}
        </div>
      )}

      {/* TAB 4: Solved Examples */}
      {activeTab === "examples" && (
        <div className="space-y-4">
          {(mod.solved_examples || []).map((ex, idx) => (
            <Card key={ex.id} className="p-6 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">Example {idx + 1}</span>
                <Badge tone={ex.difficulty === "Advanced" ? "rose" : ex.difficulty === "Intermediate" ? "amber" : "emerald"}>
                  {ex.difficulty}
                </Badge>
              </div>
              <p className="text-base font-semibold text-slate-900 dark:text-white">{ex.question}</p>
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-2 dark:border-slate-800 dark:bg-[#070b19]/80">
                <p className="text-xs font-semibold uppercase text-violet-700 dark:text-indigo-300">Step-by-Step Solution</p>
                <ol className="list-decimal space-y-1 pl-5 text-sm text-slate-700 dark:text-slate-300">
                  {(ex.steps || []).map((step, sIdx) => (
                    <li key={sIdx}>{step}</li>
                  ))}
                </ol>
                <p className="pt-2 text-sm font-bold text-emerald-600 dark:text-emerald-400">Answer: {ex.answer}</p>
                <p className="text-xs text-slate-500 dark:text-slate-400">{ex.explanation}</p>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* TAB 5: Interactive 1-Question-at-a-Time Practice System */}
      {activeTab === "practice" && (
        <div className="space-y-5">
          <Card className="flex flex-wrap items-center justify-between gap-4 p-5">
            <div>
              <h3 className="flex items-center gap-2 text-base font-semibold text-slate-900 dark:text-white">
                <Sparkles className="h-4 w-4 text-violet-600 dark:text-cyan-400" /> Interactive Practice MCQs
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                One question at a time with instant explanation. Practice history is saved separately from Assessments.
              </p>
            </div>
            <Button size="sm" variant="secondary" onClick={retryPractice}>
              <RotateCcw className="h-3.5 w-3.5" /> Restart Practice
            </Button>
          </Card>

          {practiceResult ? (
            <div className="space-y-4">
              <Card className="border-violet-200 bg-violet-50/70 p-6 flex flex-wrap items-center justify-between gap-4 dark:border-indigo-500/40 dark:bg-indigo-500/10">
                <div>
                  <p className="text-base font-bold text-slate-900 dark:text-white">Practice Summary</p>
                  <p className="text-xs text-slate-600 dark:text-slate-300">
                    Score: {practiceResult.attempt.correct_count} / {practiceResult.attempt.total_questions}
                  </p>
                </div>
                <p className="text-3xl font-extrabold text-violet-700 dark:text-cyan-300">
                  {practiceResult.attempt.accuracy_percent}%
                </p>
              </Card>

              {practiceResult.feedback.map((item, idx) => (
                <Card key={item.question_id} className={`p-5 ${item.is_correct ? "border-emerald-300 dark:border-emerald-500/30" : "border-rose-300 dark:border-rose-500/30"}`}>
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm font-semibold text-slate-900 dark:text-white">
                      Q{idx + 1}. {item.question}
                    </p>
                    <Badge tone={item.is_correct ? "emerald" : "rose"}>
                      {item.is_correct ? "Correct" : "Incorrect"}
                    </Badge>
                  </div>
                  <p className="mt-2 text-xs text-slate-600 dark:text-slate-300">
                    Your Answer:{" "}
                    <strong>
                      {item.selected_index !== null ? `${String.fromCharCode(65 + item.selected_index)}. ${item.options[item.selected_index]}` : "Skipped"}
                    </strong>{" "}
                    • Correct:{" "}
                    <strong className="text-emerald-600 dark:text-emerald-400">
                      {String.fromCharCode(65 + item.correct_index)}. {item.options[item.correct_index]}
                    </strong>
                  </p>
                  <p className="mt-1.5 text-xs text-violet-700 dark:text-indigo-200">{item.explanation}</p>
                </Card>
              ))}
            </div>
          ) : activePracticeQ ? (
            <Card className="p-6 space-y-5">
              <div className="flex items-center justify-between">
                <Badge tone="indigo">Question {qIdx + 1} of {practiceQs.length}</Badge>
                <Badge tone={activePracticeQ.difficulty === "Advanced" ? "rose" : activePracticeQ.difficulty === "Intermediate" ? "amber" : "emerald"}>
                  {activePracticeQ.difficulty}
                </Badge>
              </div>
              <p className="text-base font-semibold text-slate-900 dark:text-white">{activePracticeQ.question}</p>

              <div className="space-y-2.5">
                {activePracticeQ.options.map((opt, optIdx) => {
                  const picked = selectedOpt === optIdx;
                  return (
                    <label
                      key={optIdx}
                      className={`flex cursor-pointer items-center gap-3 rounded-xl border p-3.5 text-sm transition ${
                        picked
                          ? "border-violet-600 bg-violet-50 text-slate-900 dark:border-indigo-500 dark:bg-indigo-500/15 dark:text-white"
                          : "border-slate-200 bg-white text-slate-700 hover:border-violet-300 dark:border-slate-800 dark:bg-[#070b19]/60 dark:text-slate-300"
                      }`}
                    >
                      <input
                        type="radio"
                        name={activePracticeQ.id}
                        disabled={checkedCurrent}
                        checked={picked}
                        onChange={() => setSelectedOpt(optIdx)}
                        className="accent-violet-600"
                      />
                      <span>
                        <strong>{String.fromCharCode(65 + optIdx)}.</strong> {opt}
                      </span>
                    </label>
                  );
                })}
              </div>

              {checkedCurrent && (
                <div className="rounded-xl border border-violet-200 bg-violet-50/80 p-4 text-xs text-slate-700 dark:border-indigo-500/30 dark:bg-indigo-500/10 dark:text-indigo-200">
                  <p className="font-semibold flex items-center gap-1.5 text-violet-800 dark:text-indigo-300">
                    <CheckCircle2 className="h-4 w-4" /> Answer Recorded — Proceed to Next Question (full explanations & review unlock at completion).
                  </p>
                </div>
              )}

              <div className="flex justify-end gap-3 border-t border-slate-200 pt-4 dark:border-slate-800">
                {!checkedCurrent ? (
                  <Button type="button" onClick={handleSubmitPracticeAnswer}>
                    Submit Answer
                  </Button>
                ) : (
                  <Button type="button" loading={submittingPractice} onClick={handleNextPracticeQuestion}>
                    {qIdx < practiceQs.length - 1 ? "Next Question →" : "Finish & View Score"}
                  </Button>
                )}
              </div>
            </Card>
          ) : null}

          {(mod.practice_history || []).length > 0 && (
            <Card className="p-5 space-y-2">
              <h4 className="text-xs font-semibold uppercase text-slate-500 dark:text-slate-400">Practice History</h4>
              {mod.practice_history.slice(0, 5).map((h) => (
                <div key={h.id} className="flex justify-between text-xs text-slate-700 dark:text-slate-300">
                  <span>{h.correct_count}/{h.total_questions} correct</span>
                  <Badge tone="emerald">{h.accuracy_percent}%</Badge>
                </div>
              ))}
            </Card>
          )}
        </div>
      )}

      {/* TAB 6: Homework */}
      {activeTab === "homework" && (
        <div className="space-y-5">
          {(mod.homework || []).length === 0 ? (
            <Card className="p-6 text-sm text-slate-500 dark:text-slate-400">
              No homework assigned to this module yet.
            </Card>
          ) : (
            (mod.homework || []).map((hw) => {
              const sub = hw.my_submission;
              return (
                <Card key={hw.id} className="p-6 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <h3 className="text-lg font-bold text-slate-900 dark:text-white">{hw.title}</h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        Due: {hw.due_date} • Max Marks: {hw.max_marks}
                      </p>
                    </div>
                    <Badge tone={sub?.status === "evaluated" ? "emerald" : sub ? "indigo" : "amber"}>
                      {sub ? sub.status.replace("_", " ") : "Pending"}
                    </Badge>
                  </div>
                  <p className="text-sm text-slate-700 dark:text-slate-300">{hw.instructions}</p>

                  {sub ? (
                    <div className="space-y-4 rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs dark:border-slate-800 dark:bg-[#070b19]/80">
                      {(() => {
                        const fb = sub.objective_feedback || [];
                        const totalQ = fb.length || (hw.objective_questions || []).length;
                        const correctQ = fb.filter((f) => f.is_correct).length;
                        const incorrectQ = Math.max(0, totalQ - correctQ);
                        const pct = totalQ > 0 ? Math.round((correctQ / totalQ) * 100) : 0;
                        return (
                          <div className="grid gap-3 sm:grid-cols-4">
                            <div className="rounded-lg bg-white p-3 dark:bg-[#0c1326]">
                              <p className="text-slate-500">Total Score</p>
                              <p className="text-base font-bold text-slate-900 dark:text-white">
                                {sub.marks_awarded ?? sub.auto_score ?? 0} / {hw.max_marks}
                              </p>
                            </div>
                            <div className="rounded-lg bg-white p-3 dark:bg-[#0c1326]">
                              <p className="text-slate-500">Correct</p>
                              <p className="text-base font-bold text-emerald-600 dark:text-emerald-400">{correctQ}</p>
                            </div>
                            <div className="rounded-lg bg-white p-3 dark:bg-[#0c1326]">
                              <p className="text-slate-500">Incorrect</p>
                              <p className="text-base font-bold text-rose-600 dark:text-rose-400">{incorrectQ}</p>
                            </div>
                            <div className="rounded-lg bg-white p-3 dark:bg-[#0c1326]">
                              <p className="text-slate-500">Percentage</p>
                              <p className="text-base font-bold text-violet-700 dark:text-indigo-300">{pct}%</p>
                            </div>
                          </div>
                        );
                      })()}
                      {sub.written_response && <p className="text-slate-600 dark:text-slate-300">{sub.written_response}</p>}
                      {sub.feedback && <p className="text-violet-700 dark:text-indigo-300"><strong>Feedback:</strong> {sub.feedback}</p>}
                      {(sub.objective_feedback || []).length > 0 && (
                        <div className="space-y-2 pt-2">
                          <p className="font-bold text-slate-900 dark:text-white">Question Review &amp; Explanations</p>
                          {sub.objective_feedback.map((item, idx) => (
                            <div
                              key={item.question_id}
                              className={`rounded-lg border p-3 ${
                                item.is_correct
                                  ? "border-emerald-200 bg-emerald-50/50 dark:border-emerald-500/30 dark:bg-emerald-500/10"
                                  : "border-rose-200 bg-rose-50/50 dark:border-rose-500/30 dark:bg-rose-500/10"
                              }`}
                            >
                              <div className="flex items-center justify-between gap-2">
                                <span className="font-semibold text-slate-900 dark:text-white">
                                  Q{idx + 1}. {item.question || "Question"}
                                </span>
                                <Badge tone={item.is_correct ? "emerald" : "rose"}>
                                  {item.is_correct ? "Correct" : "Incorrect"}
                                </Badge>
                              </div>
                              <p className="mt-1 text-slate-600 dark:text-slate-300">
                                Your Answer:{" "}
                                <strong>
                                  {item.selected_index !== null && item.selected_index !== undefined
                                    ? item.options?.[item.selected_index] ?? `Option ${item.selected_index + 1}`
                                    : "Unanswered"}
                                </strong>{" "}
                                • Correct Answer:{" "}
                                <strong className="text-emerald-700 dark:text-emerald-400">
                                  {item.options?.[item.correct_index] ?? `Option ${item.correct_index + 1}`}
                                </strong>
                              </p>
                              {item.explanation && (
                                <p className="mt-1 text-violet-700 dark:text-indigo-200">
                                  <strong>Explanation:</strong> {item.explanation}
                                </p>
                              )}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ) : activeHwId !== hw.id ? (
                    <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-violet-200 bg-violet-50/70 p-4 dark:border-indigo-500/30 dark:bg-indigo-500/10">
                      <div className="text-xs text-slate-700 dark:text-slate-200">
                        <p className="font-bold">6-Minute Timed Homework ({(hw.objective_questions || []).length} Questions)</p>
                        <p className="mt-0.5 opacity-80">Timer starts when you begin and auto-submits at 00:00.</p>
                      </div>
                      <Button
                        size="sm"
                        onClick={() => {
                          setActiveHwId(hw.id);
                          setHwTimeLeft(hw.duration_seconds || 360);
                        }}
                      >
                        <Timer className="h-4 w-4" /> Start 6-Minute Homework
                      </Button>
                    </div>
                  ) : (
                    <div className="space-y-4 border-t border-slate-200 pt-4 dark:border-slate-800">
                      <div className="flex items-center justify-between rounded-xl border border-amber-200 bg-amber-50 px-4 py-2.5 text-xs font-bold text-amber-800 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-300">
                        <span className="flex items-center gap-1.5">
                          <Timer className="h-4 w-4" /> Time Remaining: {String(Math.floor(hwTimeLeft / 60)).padStart(2, "0")}:{String(hwTimeLeft % 60).padStart(2, "0")}
                        </span>
                        <span>{(hw.objective_questions || []).length} Questions</span>
                      </div>
                      {(hw.objective_questions || []).map((oq, idx) => (
                        <div key={oq.id} className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-2 dark:border-slate-800 dark:bg-[#070b19]/60">
                          <p className="text-xs font-semibold text-slate-900 dark:text-white">
                            Q{idx + 1}. {oq.question} ({oq.marks} marks)
                          </p>
                          <div className="grid gap-2 sm:grid-cols-2">
                            {oq.options.map((opt, optIdx) => (
                              <label key={optIdx} className="flex cursor-pointer items-center gap-2 text-xs text-slate-700 dark:text-slate-300">
                                <input
                                  type="radio"
                                  name={`${hw.id}-${oq.id}`}
                                  checked={hwObjAnswers[hw.id]?.[oq.id] === optIdx}
                                  onChange={() =>
                                    setHwObjAnswers((prev) => ({
                                      ...prev,
                                      [hw.id]: { ...(prev[hw.id] || {}), [oq.id]: optIdx },
                                    }))
                                  }
                                  className="accent-violet-600"
                                />
                                <span>{opt}</span>
                              </label>
                            ))}
                          </div>
                        </div>
                      ))}

                      <textarea
                        rows={3}
                        value={hwWritten[hw.id] || ""}
                        onChange={(e) => setHwWritten((p) => ({ ...p, [hw.id]: e.target.value }))}
                        placeholder="Write your working steps or explanation..."
                        className="w-full rounded-xl border border-slate-200 bg-white p-3 text-sm text-slate-900 dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                      />

                      <label className="flex cursor-pointer items-center gap-2 rounded-xl border border-dashed border-slate-300 p-3 text-xs text-slate-600 dark:border-slate-700 dark:text-slate-300">
                        <FileUp className="h-4 w-4 text-violet-600" />
                        <span>{hwFiles[hw.id] ? hwFiles[hw.id].name : "Optional: attach worksheet file"}</span>
                        <input
                          type="file"
                          className="hidden"
                          onChange={(e) => setHwFiles((p) => ({ ...p, [hw.id]: e.target.files?.[0] || null }))}
                        />
                      </label>

                      <Button loading={submittingHw} onClick={() => handleSubmitHomework(hw)}>
                        <Send className="h-4 w-4" /> Submit Homework
                      </Button>
                    </div>
                  )}
                </Card>
              );
            })
          )}
        </div>
      )}

      {/* TAB 7: Module Assessment (links to independent Assessments section) */}
      {activeTab === "assessment" && (
        <Card className="p-6 space-y-4">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white">Independent Weekly Assessment</h3>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            In SSDP, formal timed Assessments are kept completely separate from Soft Skills Modules practice.
            When you are ready to test your mastery of <strong>{mod.section}</strong> under a 30-minute timer
            with randomized Easy, Intermediate, and Advanced questions, launch the Weekly Assessment below.
          </p>
          <Link to="/student/assessments">
            <Button>
              <ClipboardCheck className="h-4 w-4" /> Go to Weekly Assessments
            </Button>
          </Link>
        </Card>
      )}
    </div>
  );
}
