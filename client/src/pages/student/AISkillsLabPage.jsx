import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import {
  ArrowLeft,
  ArrowRight,
  Award,
  BookOpen,
  Bot,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  HelpCircle,
  NotebookPen,
  RefreshCw,
  Send,
  Sparkles,
  Target,
  Timer,
} from "lucide-react";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { Badge, Button, Card, Spinner } from "../../components/ui";
import api, { extractErrorMessage } from "../../services/api";

export default function AISkillsLabPage() {
  const [roadmap, setRoadmap] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState("hub"); // hub | roadmap | practice | mistakes | chat

  // AI Practice Assistant (20-question adaptive engine)
  const [pSection, setPSection] = useState("Quantitative Aptitude");
  const [pTopic, setPTopic] = useState("");
  const [pDiff, setPDiff] = useState(""); // "" = auto adaptive
  const [sessionId, setSessionId] = useState(null);
  const [adaptiveMeta, setAdaptiveMeta] = useState(null);
  const [pQuestions, setPQuestions] = useState([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [pAnswers, setPAnswers] = useState({});
  const [pChecked, setPChecked] = useState({});
  const [pHints, setPHints] = useState({});
  const [generating, setGenerating] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [submittingPractice, setSubmittingPractice] = useState(false);
  const [practiceSummary, setPracticeSummary] = useState(null);

  // Mistake Notebook
  const [mistakes, setMistakes] = useState([]);
  const [loadingMistakes, setLoadingMistakes] = useState(false);

  // AI Chat Assistant
  const [chatInput, setChatInput] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Ask me to explain any Aptitude, Logical Reasoning, or Verbal Ability concept, or request a step-by-step worked example!",
    },
  ]);
  const [chatting, setChatting] = useState(false);

  useEffect(() => {
    api
      .get("/ai-lab/roadmap")
      .then((res) => setRoadmap(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (pQuestions.length === 0 || practiceSummary) return;
    const id = setInterval(() => setElapsedSec((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, [pQuestions.length, practiceSummary]);

  const loadMistakes = async () => {
    setLoadingMistakes(true);
    try {
      const res = await api.get("/ai-lab/mistakes");
      setMistakes(res.data?.data?.mistakes || []);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoadingMistakes(false);
    }
  };

  useEffect(() => {
    if (activeTab === "mistakes") {
      loadMistakes();
    }
  }, [activeTab]);

  const startPracticeSession = async (overrideSection, overrideTopic) => {
    setGenerating(true);
    setPracticeSummary(null);
    const sec = overrideSection || pSection;
    const top = overrideTopic !== undefined ? overrideTopic : pTopic.trim();
    try {
      const res = await api.post("/ai-lab/practice/generate", {
        section: sec,
        topic: top || null,
        difficulty: pDiff || null,
        count: 20,
      });
      const data = res.data.data;
      setSessionId(data.session_id);
      setAdaptiveMeta({
        difficulty: data.adaptive_difficulty,
        priorAccuracy: data.prior_accuracy,
        reason: data.adaptive_reason,
      });
      setPQuestions(data.questions || []);
      setCurrentIdx(0);
      setPAnswers({});
      setPChecked({});
      setPHints({});
      setElapsedSec(0);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setGenerating(false);
    }
  };

  const handleGeneratePractice = (e) => {
    e.preventDefault();
    startPracticeSession();
  };

  const handleFinishPractice = async () => {
    if (!sessionId) return;
    setSubmittingPractice(true);
    try {
      const res = await api.post("/ai-lab/practice/submit", {
        session_id: sessionId,
        section: pSection,
        topic: pTopic.trim() || null,
        difficulty: adaptiveMeta?.difficulty || pDiff || "Intermediate",
        questions: pQuestions,
        answers: pAnswers,
        time_taken_seconds: elapsedSec,
      });
      setPracticeSummary(res.data.data);
      toast.success("Practice session evaluated and mastery updated!");
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmittingPractice(false);
    }
  };

  const handleSendChat = async (e) => {
    e.preventDefault();
    const msg = chatInput.trim();
    if (!msg) return;
    setMessages((prev) => [...prev, { role: "user", text: msg }]);
    setChatInput("");
    setChatting(true);
    try {
      const res = await api.post("/ai-lab/chat", { message: msg });
      const { reply, notice } = res.data.data;
      setMessages((prev) => [...prev, { role: "assistant", text: reply, notice }]);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setChatting(false);
    }
  };

  const formatTime = (sec) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  };

  if (loading) return <Spinner label="Analyzing your competency gaps for AI Skills Lab..." />;

  const currentQ = pQuestions[currentIdx];
  const answeredCount = Object.keys(pAnswers).length;

  return (
    <div className="space-y-6">
      <PageBreadcrumb items={[{ label: "AI Skills Lab" }]} />

      {/* Header Banner */}
      <div className="rounded-3xl bg-gradient-to-r from-[#2e1065] via-[#4c1d95] to-indigo-700 p-6 text-white shadow-xl sm:p-8">
        <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-[11px] font-semibold">
          <Sparkles className="h-3.5 w-3.5" /> AI-Driven Personalized Path
        </span>
        <h2 className="mt-3 text-2xl font-extrabold sm:text-3xl">Your Tailored Soft-Skills Roadmap</h2>
        <p className="mt-1.5 max-w-2xl text-sm text-violet-100">
          Curriculum tailored to your identified competency gaps to strengthen your skills and maximize your placement success.
        </p>

        <div className="mt-5 flex flex-wrap gap-2">
          {[
            ["roadmap", "1. Prioritized Roadmap"],
            ["practice", "2. AI Practice Assistant (20 Qs)"],
            ["mistakes", "3. Mistake Notebook"],
            ["chat", "4. AI Chat Assistant"],
          ].map(([id, label]) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`rounded-xl px-4 py-2 text-xs font-semibold transition ${
                activeTab === id ? "bg-white text-violet-800 shadow-sm" : "bg-white/15 text-white hover:bg-white/25"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      {activeTab === "hub" && (
        <div className="grid gap-4 sm:grid-cols-2">
          {[
            {
              id: "roadmap",
              title: "1. Prioritize Roadmap",
              desc: "View your personalized learning milestones, weak topics, and strong areas based on your real performance.",
              icon: Target,
              badge: "Personalized Path",
            },
            {
              id: "practice",
              title: "2. AI Practice Assistant",
              desc: "Generate 20 adaptive MCQ questions with dynamic variations, timer, hints, and instant explanations.",
              icon: Sparkles,
              badge: "20 Adaptive Qs",
            },
            {
              id: "mistakes",
              title: "3. Mistake Notebook",
              desc: "Review incorrect answers from assessments and practice sessions with step-by-step explanations.",
              icon: NotebookPen,
              badge: "Error Review",
            },
            {
              id: "chat",
              title: "4. AI Chat Assistant",
              desc: "Ask the AI tutor to explain concepts, grammar rules, shortcuts, or walk through problems step by step.",
              icon: Bot,
              badge: "24/7 Tutor",
            },
          ].map((opt) => {
            const Icon = opt.icon;
            return (
              <Card
                key={opt.id}
                onClick={() => setActiveTab(opt.id)}
                className="cursor-pointer p-6 transition hover:border-violet-400 hover:shadow-md dark:hover:border-indigo-500/60"
              >
                <div className="flex items-center justify-between">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-100 text-violet-700 dark:bg-indigo-500/20 dark:text-indigo-300">
                    <Icon className="h-5 w-5" />
                  </div>
                  <Badge tone="indigo">{opt.badge}</Badge>
                </div>
                <h3 className="mt-4 text-base font-bold text-slate-900 dark:text-white">{opt.title}</h3>
                <p className="mt-1.5 text-xs leading-relaxed text-slate-600 dark:text-slate-300">{opt.desc}</p>
                <div className="mt-4 inline-flex items-center gap-1.5 text-xs font-semibold text-violet-700 dark:text-indigo-400">
                  Open {opt.title.split(". ")[1]} <ArrowRight className="h-3.5 w-3.5" />
                </div>
              </Card>
            );
          })}
        </div>
      )}

      {activeTab !== "hub" && (
        <div className="flex items-center justify-between">
          <Button size="sm" variant="secondary" onClick={() => setActiveTab("hub")}>
            <ArrowLeft className="h-4 w-4" /> Back to AI Skill Lab Options
          </Button>
        </div>
      )}

      {activeTab === "roadmap" && (
        <div className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2">
            <Card className="p-5 space-y-2">
              <p className="flex items-center gap-1.5 text-xs font-bold uppercase text-amber-600 dark:text-amber-300">
                <Target className="h-4 w-4" /> Identified Weak Areas (&lt;70%)
              </p>
              <div className="flex flex-wrap gap-2">
                {(roadmap?.weak_areas || []).length === 0 ? (
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    {roadmap?.has_assessment_data
                      ? "No weak topics below 70% detected!"
                      : "Complete an assessment or practice quiz to identify weak topics."}
                  </p>
                ) : (
                  roadmap.weak_areas.map((w) => <Badge key={w} tone="amber">{w}</Badge>)
                )}
              </div>
            </Card>
            <Card className="p-5 space-y-2">
              <p className="flex items-center gap-1.5 text-xs font-bold uppercase text-emerald-600 dark:text-emerald-300">
                <CheckCircle2 className="h-4 w-4" /> Strong Areas (≥70%)
              </p>
              <div className="flex flex-wrap gap-2">
                {(roadmap?.strong_areas || []).length === 0 ? (
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Strong topics will appear here once you score 70%+ in practice or assessments.
                  </p>
                ) : (
                  roadmap.strong_areas.map((s) => <Badge key={s} tone="emerald">{s}</Badge>)
                )}
              </div>
            </Card>
          </div>

          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">Prioritized Learning Milestones</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Generated from your actual assessment, practice, and module completion records
                </p>
              </div>
              <Link to="/student/modules" className="text-xs font-semibold text-violet-600 hover:underline dark:text-indigo-400">
                Browse All Modules →
              </Link>
            </div>

            {(roadmap?.milestones || []).map((m) => (
              <Card key={m.module_id} className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center">
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="flex h-6 w-6 items-center justify-center rounded-full bg-violet-100 text-xs font-bold text-violet-700 dark:bg-indigo-500/20 dark:text-indigo-300">
                      {m.priority}
                    </span>
                    <Badge tone={m.priority_level === "High Priority" ? "rose" : m.priority_level === "Medium Priority" ? "amber" : "indigo"}>
                      {m.priority_level}
                    </Badge>
                    <span className="text-xs text-slate-500 dark:text-slate-400">{m.section}</span>
                  </div>
                  <h4 className="text-base font-bold text-slate-900 dark:text-white">{m.topic_name}</h4>
                  <p className="text-xs text-slate-600 dark:text-slate-400">{m.reason}</p>
                  <div className="flex flex-wrap gap-4 pt-1 text-xs text-slate-500 dark:text-slate-400">
                    <span className="flex items-center gap-1"><Clock className="h-3.5 w-3.5" /> {m.estimated_minutes} mins</span>
                    <span className="flex items-center gap-1"><BookOpen className="h-3.5 w-3.5" /> {m.lessons_count} lessons</span>
                    <span className="flex items-center gap-1 font-semibold text-amber-600 dark:text-amber-300">
                      <Award className="h-3.5 w-3.5" /> +{m.skill_points} pts
                    </span>
                  </div>
                </div>
                <Link to={`/student/modules/${m.module_id}`}>
                  <Button size="sm">
                    Start Milestone <ArrowRight className="h-3.5 w-3.5" />
                  </Button>
                </Link>
              </Card>
            ))}
          </div>
        </div>
      )}

      {activeTab === "practice" && (
        <div className="space-y-4">
          <Card className="p-5">
            <div className="mb-3">
              <h3 className="text-base font-bold text-slate-900 dark:text-white">Adaptive 20-Question Practice Engine</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Automatically scales difficulty from your prior accuracy (&lt;50% Easy, 50–80% Intermediate, &gt;80% Advanced) with dynamic numerical variations.
              </p>
            </div>
            <form onSubmit={handleGeneratePractice} className="grid gap-3 sm:grid-cols-4">
              <select
                value={pSection}
                onChange={(e) => setPSection(e.target.value)}
                className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              >
                <option value="Quantitative Aptitude">Quantitative Aptitude</option>
                <option value="Logical Reasoning">Logical Reasoning</option>
                <option value="Verbal Ability">Verbal Ability</option>
              </select>
              <input
                value={pTopic}
                onChange={(e) => setPTopic(e.target.value)}
                placeholder="Topic (e.g. Percentages, Series)"
                className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
              <select
                value={pDiff}
                onChange={(e) => setPDiff(e.target.value)}
                className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              >
                <option value="">Auto Adaptive Difficulty</option>
                <option value="Easy">Easy</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Advanced">Advanced</option>
              </select>
              <Button type="submit" loading={generating}>
                Generate 20 Questions
              </Button>
            </form>
          </Card>

          {adaptiveMeta && (
            <Card className="flex flex-wrap items-center justify-between gap-3 border-violet-200 bg-violet-50/60 p-4 dark:border-indigo-500/30 dark:bg-indigo-500/10">
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <Badge tone="indigo">Adaptive Level: {adaptiveMeta.difficulty}</Badge>
                {adaptiveMeta.priorAccuracy !== null && adaptiveMeta.priorAccuracy !== undefined && (
                  <Badge tone="slate">Prior Accuracy: {adaptiveMeta.priorAccuracy}%</Badge>
                )}
                <span className="text-slate-700 dark:text-slate-300">{adaptiveMeta.reason}</span>
              </div>
              <div className="flex items-center gap-3 text-xs font-semibold text-slate-700 dark:text-slate-200">
                <span className="flex items-center gap-1"><Timer className="h-3.5 w-3.5" /> {formatTime(elapsedSec)}</span>
                <span>Answered: {answeredCount}/{pQuestions.length}</span>
              </div>
            </Card>
          )}

          {practiceSummary ? (
            <Card className="p-6 space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-4 dark:border-slate-800">
                <div>
                  <Badge tone="emerald">Practice Session Completed</Badge>
                  <h3 className="mt-2 text-2xl font-extrabold text-slate-900 dark:text-white">
                    Score: {practiceSummary.correct_count} / {practiceSummary.total_questions} ({practiceSummary.accuracy_percent}%)
                  </h3>
                  <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">
                    Adaptive mastery updated based on your {practiceSummary.accuracy_percent}% accuracy.
                  </p>
                </div>
                <Button onClick={() => startPracticeSession()}>
                  <RefreshCw className="h-4 w-4" /> Start Next Adaptive Set
                </Button>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="rounded-xl border border-slate-200 p-4 dark:border-slate-800">
                  <p className="text-xs font-bold uppercase text-amber-600 dark:text-amber-300">Weak Topics Identified</p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {(practiceSummary.weak_topics || []).length === 0 ? (
                      <span className="text-xs text-slate-500">Great job — no weak topics in this set!</span>
                    ) : (
                      practiceSummary.weak_topics.map((t) => <Badge key={t} tone="amber">{t}</Badge>)
                    )}
                  </div>
                </div>
                <div className="rounded-xl border border-slate-200 p-4 dark:border-slate-800">
                  <p className="text-xs font-bold uppercase text-violet-600 dark:text-indigo-300">Recommended Next Step</p>
                  <p className="mt-2 text-sm font-semibold text-slate-900 dark:text-white">
                    Next Recommended Difficulty: {practiceSummary.recommended_next_difficulty}
                  </p>
                  <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                    Incorrect questions were automatically saved to your Mistake Notebook.
                  </p>
                </div>
              </div>
            </Card>
          ) : (
            currentQ && (
              <div className="grid gap-4 lg:grid-cols-[1fr_260px]">
                <Card className="p-6 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-bold uppercase text-violet-600 dark:text-indigo-400">
                      Question {currentIdx + 1} of {pQuestions.length} • {currentQ.module_name}
                    </span>
                    <div className="flex items-center gap-2">
                      <Badge tone="indigo">{currentQ.difficulty}</Badge>
                      <button
                        type="button"
                        onClick={() => setPHints((p) => ({ ...p, [currentQ.id]: !p[currentQ.id] }))}
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
                      >
                        <HelpCircle className="h-3.5 w-3.5" /> Hint
                      </button>
                    </div>
                  </div>

                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-violet-100 dark:bg-slate-800">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-violet-600 to-purple-500 transition-all"
                      style={{ width: `${Math.round(((currentIdx + 1) / pQuestions.length) * 100)}%` }}
                    />
                  </div>

                  {pHints[currentQ.id] && (
                    <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-800 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-200">
                      <strong>Hint:</strong> {currentQ.hint}
                    </div>
                  )}

                  <p className="text-base font-semibold text-slate-900 dark:text-white">{currentQ.question_text}</p>

                  <div className="space-y-2">
                    {currentQ.options.map((opt, idx) => {
                      const selected = pAnswers[currentQ.id] === idx;
                      const checked = pChecked[currentQ.id];
                      const isCorrect = idx === currentQ.correct_index;
                      let cls = "border-slate-200 bg-white text-slate-800 dark:border-slate-700 dark:bg-[#070b19] dark:text-slate-200";
                      if (checked && isCorrect) {
                        cls = "border-emerald-500 bg-emerald-50 text-emerald-900 dark:bg-emerald-500/15 dark:text-emerald-200";
                      } else if (checked && selected && !isCorrect) {
                        cls = "border-rose-500 bg-rose-50 text-rose-900 dark:bg-rose-500/15 dark:text-rose-200";
                      } else if (selected) {
                        cls = "border-violet-600 bg-violet-50 text-violet-900 dark:border-indigo-500 dark:bg-indigo-500/15 dark:text-white";
                      }
                      return (
                        <button
                          key={idx}
                          type="button"
                          onClick={() => !checked && setPAnswers((p) => ({ ...p, [currentQ.id]: idx }))}
                          className={`flex w-full items-center gap-3 rounded-xl border px-4 py-3 text-left text-sm transition ${cls}`}
                        >
                          <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-current text-xs font-bold">
                            {String.fromCharCode(65 + idx)}
                          </span>
                          <span>{opt}</span>
                        </button>
                      );
                    })}
                  </div>

                  {pChecked[currentQ.id] && (
                    <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs text-slate-700 dark:border-slate-800 dark:bg-[#070b19] dark:text-slate-300">
                      <span className="font-bold text-emerald-600 dark:text-emerald-400">Explanation: </span>
                      {currentQ.explanation}
                    </div>
                  )}

                  <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        variant="secondary"
                        disabled={currentIdx === 0}
                        onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                      >
                        <ChevronLeft className="h-4 w-4" /> Prev
                      </Button>
                      <Button
                        size="sm"
                        variant="secondary"
                        disabled={currentIdx === pQuestions.length - 1}
                        onClick={() => setCurrentIdx((i) => Math.min(pQuestions.length - 1, i + 1))}
                      >
                        Next <ChevronRight className="h-4 w-4" />
                      </Button>
                    </div>

                    <div className="flex gap-2">
                      {pAnswers[currentQ.id] !== undefined && !pChecked[currentQ.id] && (
                        <Button
                          size="sm"
                          variant="secondary"
                          onClick={() => setPChecked((p) => ({ ...p, [currentQ.id]: true }))}
                        >
                          Check Answer
                        </Button>
                      )}
                      <Button size="sm" loading={submittingPractice} onClick={handleFinishPractice}>
                        Submit Practice ({answeredCount}/{pQuestions.length})
                      </Button>
                    </div>
                  </div>
                </Card>

                {/* Question Navigator */}
                <Card className="p-4 space-y-3 h-fit">
                  <p className="text-xs font-bold uppercase text-slate-500 dark:text-slate-400">Question Navigator</p>
                  <div className="grid grid-cols-5 gap-2">
                    {pQuestions.map((q, idx) => {
                      const isAns = pAnswers[q.id] !== undefined;
                      const isCur = idx === currentIdx;
                      return (
                        <button
                          key={q.id}
                          type="button"
                          onClick={() => setCurrentIdx(idx)}
                          className={`h-8 rounded-lg text-xs font-bold transition ${
                            isCur
                              ? "bg-violet-600 text-white"
                              : isAns
                              ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300"
                              : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400"
                          }`}
                        >
                          {idx + 1}
                        </button>
                      );
                    })}
                  </div>
                </Card>
              </div>
            )
          )}
        </div>
      )}

      {activeTab === "mistakes" && (
        <Card className="p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <NotebookPen className="h-5 w-5 text-violet-600 dark:text-indigo-400" />
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">Mistake Notebook</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Incorrect answers from your assessments and AI practice sessions are saved here automatically.
                </p>
              </div>
            </div>
            <Button size="sm" variant="secondary" onClick={loadMistakes}>
              <RefreshCw className="h-3.5 w-3.5" /> Refresh
            </Button>
          </div>

          {loadingMistakes ? (
            <Spinner label="Loading saved mistakes..." />
          ) : mistakes.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-200 p-8 text-center text-sm text-slate-500 dark:border-slate-800 dark:text-slate-400">
              No mistakes recorded yet. Complete an assessment or AI practice session to track and review errors.
            </div>
          ) : (
            <div className="space-y-3">
              {mistakes.map((m) => (
                <div key={m.id} className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-2 dark:border-slate-800 dark:bg-[#070b19]/70">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Badge tone="indigo">{m.topic || m.section}</Badge>
                      <span className="text-xs text-slate-500">
                        {m.attempted_at ? new Date(m.attempted_at).toLocaleDateString() : ""}
                      </span>
                    </div>
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => {
                        setPSection(m.section || "Quantitative Aptitude");
                        setPTopic(m.topic || "");
                        setActiveTab("practice");
                        startPracticeSession(m.section || "Quantitative Aptitude", m.topic || "");
                      }}
                    >
                      Practice This Topic
                    </Button>
                  </div>
                  <p className="text-sm font-semibold text-slate-900 dark:text-white">{m.question_text}</p>
                  <div className="grid gap-2 text-xs sm:grid-cols-2">
                    <div className="rounded-lg bg-rose-50 px-3 py-2 text-rose-800 dark:bg-rose-500/10 dark:text-rose-300">
                      <strong>Your Answer:</strong> {m.options?.[m.selected_index] ?? "Not answered"}
                    </div>
                    <div className="rounded-lg bg-emerald-50 px-3 py-2 text-emerald-800 dark:bg-emerald-500/10 dark:text-emerald-300">
                      <strong>Correct Answer:</strong> {m.options?.[m.correct_index] ?? "—"}
                    </div>
                  </div>
                  {m.explanation && (
                    <p className="text-xs text-slate-600 dark:text-slate-300">
                      <strong>Explanation:</strong> {m.explanation}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </Card>
      )}

      {activeTab === "chat" && (
        <Card className="p-5 space-y-4">
          <div className="flex items-center gap-2 border-b border-slate-200 pb-3 dark:border-slate-800">
            <Bot className="h-5 w-5 text-violet-600 dark:text-indigo-400" />
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">SSDP Conversational AI Tutor</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Ask for concept explanations, grammar rules, shortcuts, or step-by-step solutions
              </p>
            </div>
          </div>

          <div className="max-h-96 space-y-3 overflow-y-auto pr-1">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm whitespace-pre-line ${
                    m.role === "user"
                      ? "bg-violet-600 text-white"
                      : "border border-slate-200 bg-slate-50 text-slate-800 dark:border-slate-800 dark:bg-[#070b19] dark:text-slate-200"
                  }`}
                >
                  {m.text}
                  {m.notice && (
                    <p className="mt-2 border-t border-slate-200 pt-1.5 text-[11px] text-amber-600 dark:border-slate-700 dark:text-amber-300">
                      {m.notice}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>

          <form onSubmit={handleSendChat} className="flex gap-2">
            <input
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              placeholder="e.g., Explain Percentages shortcut or Subject-Verb Agreement rules..."
              className="flex-1 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm text-slate-900 dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
            <Button type="submit" loading={chatting}>
              <Send className="h-4 w-4" /> Ask
            </Button>
          </form>
        </Card>
      )}
    </div>
  );
}
