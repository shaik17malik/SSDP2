import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { ArrowLeft, FileUp, ImagePlus, Plus, Settings2, Trash2 } from "lucide-react";
import { Badge, Button, Card, Modal, Spinner } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

export default function QuestionBankManagePage() {
  const { user } = useAuth();
  const [questions, setQuestions] = useState([]);
  const [counts, setCounts] = useState({});
  const [assessments, setAssessments] = useState([]);
  const [sectionFilter, setSectionFilter] = useState("Quantitative Aptitude");
  const [loading, setLoading] = useState(true);

  const [qModal, setQModal] = useState(false);
  const [qForm, setQForm] = useState({
    section: "Quantitative Aptitude",
    module_name: "Number System & Divisibility",
    question_text: "",
    optA: "",
    optB: "",
    optC: "",
    optD: "",
    correct_index: 0,
    explanation: "",
    difficulty: "Easy",
    marks: 1,
    image_url: "",
  });

  const [cfgModal, setCfgModal] = useState(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [qbRes, aRes] = await Promise.all([
        api.get("/assessments/question-bank", { params: { section: sectionFilter, limit: 60 } }),
        api.get("/assessments"),
      ]);
      setQuestions(qbRes.data.data.questions || []);
      setCounts(qbRes.data.data.counts || {});
      setAssessments(aRes.data.data.assessments || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [sectionFilter]);

  const handleUploadImage = async (file) => {
    if (!file) return;
    try {
      const fd = new FormData();
      fd.append("file", file);
      const res = await api.post("/assessments/upload-image", fd);
      setQForm((p) => ({ ...p, image_url: res.data.data.url }));
      toast.success("Question image uploaded.");
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleUploadPaper = async (assessmentId, file) => {
    if (!file) return;
    try {
      const fd = new FormData();
      fd.append("file", file);
      await api.post(`/assessments/${assessmentId}/upload-paper`, fd);
      toast.success("PDF question paper uploaded.");
      loadData();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleAddQuestion = async (e) => {
    e.preventDefault();
    try {
      await api.post("/assessments/question-bank", {
        section: qForm.section,
        module_name: qForm.module_name,
        question_text: qForm.question_text,
        options: [qForm.optA, qForm.optB, qForm.optC, qForm.optD],
        correct_index: Number(qForm.correct_index),
        explanation: qForm.explanation,
        difficulty: qForm.difficulty,
        marks: Number(qForm.marks),
        image_url: qForm.image_url || null,
      });
      toast.success("Question added to assessment bank.");
      setQModal(false);
      loadData();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDelete = async (id) => {
    await api.delete(`/assessments/question-bank/${id}`);
    toast.success("Question removed from active bank.");
    loadData();
  };

  const handleSaveConfig = async (e) => {
    e.preventDefault();
    try {
      await api.put(`/assessments/${cfgModal.id}/config`, {
        title: cfgModal.title,
        week_label: cfgModal.week_label || "Week 1",
        description: cfgModal.description,
        question_count: Number(cfgModal.question_count),
        duration_minutes: Number(cfgModal.duration_minutes),
        marks_per_question: Number(cfgModal.marks_per_question),
        difficulty_distribution: {
          Easy: Number(cfgModal.difficulty_distribution?.Easy ?? 40),
          Intermediate: Number(cfgModal.difficulty_distribution?.Intermediate ?? 40),
          Advanced: Number(cfgModal.difficulty_distribution?.Advanced ?? 20),
        },
        section_distribution: cfgModal.section_distribution || {},
      });
      toast.success("Assessment configuration saved.");
      setCfgModal(null);
      loadData();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  return (
    <div className="space-y-6">
      {user?.role === "admin" && (
        <div>
          <Link
            to="/admin"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-violet-700 hover:text-violet-900 dark:text-indigo-400 dark:hover:text-indigo-300"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Back to Admin Overview
          </Link>
        </div>
      )}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold tracking-tight text-[#111827] dark:text-white">
            Assessment Question Banks &amp; Test Configuration
          </h2>
          <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
            Manage section question banks, upload PDF papers &amp; images, and configure Combined Assessment rules.
          </p>
        </div>
        <Button size="sm" onClick={() => setQModal(true)}>
          <Plus className="h-4 w-4" /> Add Bank Question
        </Button>
      </div>

      {/* Assessment Configs + PDF Upload */}
      <div className="grid gap-4 md:grid-cols-2">
        {assessments.map((a) => (
          <Card key={a.id} className="p-5 space-y-3">
            <div className="flex items-center justify-between">
              <Badge tone="indigo">{a.category}</Badge>
              <span className="text-xs font-medium text-[#4B5563] dark:text-slate-300">
                {a.question_count} Qs • {a.duration_minutes} mins • {a.total_marks} marks
              </span>
            </div>
            <p className="font-semibold text-[#111827] dark:text-white">{a.title}</p>
            <div className="flex flex-wrap gap-2">
              <Button size="sm" variant="secondary" onClick={() => setCfgModal(a)}>
                <Settings2 className="h-3.5 w-3.5" /> Configure
              </Button>
              <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-[#111827] hover:bg-slate-50 dark:border-slate-700 dark:bg-[#121b36] dark:text-slate-200 dark:hover:bg-[#1a2548]">
                <FileUp className="h-3.5 w-3.5 text-violet-600 dark:text-cyan-400" />
                {a.pdf_paper ? "Replace PDF Paper" : "Upload PDF Paper"}
                <input
                  type="file"
                  accept=".pdf"
                  className="hidden"
                  onChange={(e) => handleUploadPaper(a.id, e.target.files?.[0])}
                />
              </label>
            </div>
          </Card>
        ))}
      </div>

      {/* Section Filter */}
      <div className="flex flex-wrap gap-2">
        {["Quantitative Aptitude", "Logical Reasoning", "Verbal Ability"].map((sec) => (
          <button
            key={sec}
            onClick={() => setSectionFilter(sec)}
            className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
              sectionFilter === sec
                ? "bg-violet-600 text-white shadow-sm"
                : "border border-slate-300 bg-white text-[#374151] hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300"
            }`}
          >
            {sec} ({counts[sec] ?? 0} Qs)
          </button>
        ))}
      </div>

      {loading ? (
        <Spinner label="Loading question bank..." />
      ) : (
        <div className="space-y-3">
          {questions.map((q) => (
            <Card key={q.id} className="p-4 flex items-start justify-between gap-4">
              <div className="space-y-1">
                <div className="flex flex-wrap gap-2">
                  <Badge tone="indigo">{q.module_name}</Badge>
                  <Badge tone={q.difficulty === "Advanced" ? "rose" : q.difficulty === "Intermediate" ? "amber" : "emerald"}>
                    {q.difficulty}
                  </Badge>
                  <Badge tone="slate">{q.marks} mark(s)</Badge>
                </div>
                <p className="text-sm font-semibold text-[#111827] dark:text-white">{q.question_text}</p>
                <p className="text-xs font-semibold text-emerald-700 dark:text-emerald-400">
                  Correct: {String.fromCharCode(65 + q.correct_index)}. {q.options[q.correct_index]}
                </p>
              </div>
              <button
                onClick={() => handleDelete(q.id)}
                className="rounded-lg p-2 text-[#4B5563] hover:bg-rose-50 hover:text-rose-600 dark:text-slate-400 dark:hover:bg-rose-500/10 dark:hover:text-rose-400"
                title="Remove question"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </Card>
          ))}
        </div>
      )}

      {/* Add Question Modal */}
      <Modal open={qModal} onClose={() => setQModal(false)} title="Add Assessment Bank Question">
        <form onSubmit={handleAddQuestion} className="space-y-3 text-sm">
          <div className="grid grid-cols-2 gap-3">
            <select
              value={qForm.section}
              onChange={(e) => setQForm({ ...qForm, section: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            >
              <option value="Quantitative Aptitude">Quantitative Aptitude</option>
              <option value="Logical Reasoning">Logical Reasoning</option>
              <option value="Verbal Ability">Verbal Ability</option>
            </select>
            <input
              required
              placeholder="Module Name"
              value={qForm.module_name}
              onChange={(e) => setQForm({ ...qForm, module_name: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
          </div>
          <textarea
            rows={3}
            required
            placeholder="Question text..."
            value={qForm.question_text}
            onChange={(e) => setQForm({ ...qForm, question_text: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white p-3 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <div className="grid grid-cols-2 gap-2">
            {["optA", "optB", "optC", "optD"].map((k, idx) => (
              <input
                key={k}
                required
                placeholder={`Option ${String.fromCharCode(65 + idx)}`}
                value={qForm[k]}
                onChange={(e) => setQForm({ ...qForm, [k]: e.target.value })}
                className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
            ))}
          </div>
          <div className="grid grid-cols-3 gap-2">
            <select
              value={qForm.correct_index}
              onChange={(e) => setQForm({ ...qForm, correct_index: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            >
              <option value={0}>Correct: A</option>
              <option value={1}>Correct: B</option>
              <option value={2}>Correct: C</option>
              <option value={3}>Correct: D</option>
            </select>
            <select
              value={qForm.difficulty}
              onChange={(e) => setQForm({ ...qForm, difficulty: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            >
              <option value="Easy">Easy</option>
              <option value="Intermediate">Intermediate</option>
              <option value="Advanced">Advanced</option>
            </select>
            <input
              type="number"
              min={1}
              max={10}
              value={qForm.marks}
              onChange={(e) => setQForm({ ...qForm, marks: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
          </div>
          <textarea
            rows={2}
            required
            placeholder="Detailed solution explanation..."
            value={qForm.explanation}
            onChange={(e) => setQForm({ ...qForm, explanation: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white p-3 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <label className="flex cursor-pointer items-center gap-2 rounded-xl border border-dashed border-slate-300 p-3 text-xs font-medium text-[#374151] dark:border-slate-700 dark:text-slate-300">
            <ImagePlus className="h-4 w-4 text-violet-600 dark:text-cyan-400" />
            <span>{qForm.image_url ? "Image attached ✓" : "Optional: upload question image"}</span>
            <input type="file" accept="image/*" className="hidden" onChange={(e) => handleUploadImage(e.target.files?.[0])} />
          </label>
          <Button type="submit" className="w-full">Save Question</Button>
        </form>
      </Modal>

      {/* Configure Assessment Modal */}
      <Modal open={Boolean(cfgModal)} onClose={() => setCfgModal(null)} title={`Configure ${cfgModal?.title || ""}`}>
        {cfgModal && (
          <form onSubmit={handleSaveConfig} className="space-y-4 text-sm">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Assessment Title</label>
                <input
                  required
                  value={cfgModal.title}
                  onChange={(e) => setCfgModal({ ...cfgModal, title: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Assessment Week</label>
                <select
                  value={cfgModal.week_label || "Week 1"}
                  onChange={(e) => setCfgModal({ ...cfgModal, week_label: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                >
                  <option value="Week 1">Week 1</option>
                  <option value="Week 2">Week 2</option>
                  <option value="Week 3">Week 3</option>
                  <option value="Week 4">Week 4</option>
                </select>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Questions Count</label>
                <input
                  type="number"
                  min={5}
                  max={60}
                  value={cfgModal.question_count}
                  onChange={(e) => setCfgModal({ ...cfgModal, question_count: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Duration (mins)</label>
                <input
                  type="number"
                  min={5}
                  max={180}
                  value={cfgModal.duration_minutes}
                  onChange={(e) => setCfgModal({ ...cfgModal, duration_minutes: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Marks / Question</label>
                <input
                  type="number"
                  min={1}
                  max={10}
                  value={cfgModal.marks_per_question}
                  onChange={(e) => setCfgModal({ ...cfgModal, marks_per_question: e.target.value })}
                  className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
                />
              </div>
            </div>

            {cfgModal.category === "Combined" && (
              <div className="space-y-2 rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-[#070b19]">
                <p className="text-xs font-semibold text-violet-700 dark:text-cyan-300">Subject-Wise Question Ratio</p>
                <div className="grid grid-cols-3 gap-2">
                  {["Quantitative Aptitude", "Logical Reasoning", "Verbal Ability"].map((sec) => (
                    <div key={sec}>
                      <label className="mb-1 block text-[11px] font-medium text-[#4B5563] dark:text-slate-400">{sec}</label>
                      <input
                        type="number"
                        min={1}
                        max={30}
                        value={cfgModal.section_distribution?.[sec] ?? 5}
                        onChange={(e) =>
                          setCfgModal({
                            ...cfgModal,
                            section_distribution: {
                              ...(cfgModal.section_distribution || {}),
                              [sec]: Number(e.target.value),
                            },
                          })
                        }
                        className="w-full rounded-xl border border-slate-700 bg-[#0c1326] px-3 py-1.5 text-white"
                      />
                    </div>
                  ))}
                </div>
              </div>
            )}

            <Button type="submit" className="w-full">Save Configuration</Button>
          </form>
        )}
      </Modal>
    </div>
  );
}
