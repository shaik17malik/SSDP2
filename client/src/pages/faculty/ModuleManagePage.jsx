import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { ArrowLeft, FilePlus2, Plus } from "lucide-react";
import { Badge, Button, Card, Modal, Spinner } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api, { extractErrorMessage } from "../../services/api";

export default function ModuleManagePage() {
  const { user } = useAuth();
  const [sections, setSections] = useState([]);
  const [modules, setModules] = useState([]);
  const [loading, setLoading] = useState(true);

  const [modModal, setModModal] = useState(false);
  const [modForm, setModForm] = useState({
    title: "",
    section: "Quantitative Aptitude",
    difficulty: "Beginner",
    description: "",
    introduction: "",
    conceptTitle: "1. Core Concept",
    conceptExplanation: "",
    formulaTitle: "Key Formula / Rule",
    formulaText: "",
    exampleQuestion: "",
    exampleAnswer: "",
    exampleExplanation: "",
    practiceQuestion: "",
    optA: "",
    optB: "",
    optC: "",
    optD: "",
    correctIdx: 0,
    practiceExp: "",
  });

  const [hwModal, setHwModal] = useState(false);
  const [hwForm, setHwForm] = useState({
    module_id: "",
    title: "",
    instructions: "",
    due_date: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
    max_marks: 20,
  });

  const loadAll = async () => {
    setLoading(true);
    try {
      const [sRes, mRes] = await Promise.all([
        api.get("/modules/sections", { params: { include_inactive: true } }),
        api.get("/modules", { params: { include_unpublished: true } }),
      ]);
      const secs = sRes.data.data.sections || [];
      const mods = mRes.data.data.modules || [];
      setSections(secs);
      setModules(mods);
      if (mods.length && !hwForm.module_id) {
        setHwForm((p) => ({ ...p, module_id: mods[0].id }));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleCreateModule = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        title: modForm.title,
        section: modForm.section,
        difficulty: modForm.difficulty,
        description: modForm.description,
        introduction: modForm.introduction || modForm.description,
        concepts: modForm.conceptExplanation
          ? [
              {
                id: `c-${Date.now()}`,
                title: modForm.conceptTitle,
                explanation: modForm.conceptExplanation,
              },
            ]
          : [],
        formulas_and_shortcuts: modForm.formulaText
          ? [
              {
                id: `f-${Date.now()}`,
                title: modForm.formulaTitle,
                formula: modForm.formulaText,
              },
            ]
          : [],
        solved_examples: modForm.exampleQuestion
          ? [
              {
                id: `e-${Date.now()}`,
                difficulty: "Easy",
                question: modForm.exampleQuestion,
                steps: [modForm.exampleExplanation || "Apply the core concept step by step."],
                answer: modForm.exampleAnswer,
                explanation: modForm.exampleExplanation || modForm.exampleAnswer,
              },
            ]
          : [],
        practice_questions: modForm.practiceQuestion
          ? [
              {
                id: `p-${Date.now()}`,
                difficulty: "Easy",
                question: modForm.practiceQuestion,
                options: [modForm.optA, modForm.optB, modForm.optC, modForm.optD],
                correct_index: Number(modForm.correctIdx),
                explanation: modForm.practiceExp || "Verified solution.",
              },
            ]
          : [],
      };
      await api.post("/modules", payload);
      toast.success("Learning module created!");
      setModModal(false);
      loadAll();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleCreateHomework = async (e) => {
    e.preventDefault();
    try {
      await api.post("/homework", {
        ...hwForm,
        max_marks: Number(hwForm.max_marks),
      });
      toast.success("Homework assigned to module!");
      setHwModal(false);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const togglePublish = async (m) => {
    await api.patch(`/modules/${m.id}`, { is_published: !m.is_published });
    toast.success(`Module ${m.is_published ? "hidden" : "published"}.`);
    loadAll();
  };

  const toggleSectionActive = async (sec) => {
    try {
      await api.patch(`/modules/sections/${sec.slug}`, { is_active: !sec.is_active });
      toast.success(`${sec.name} ${sec.is_active ? "disabled" : "enabled"}.`);
      loadAll();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  if (loading) return <Spinner label="Loading SSDP curriculum manager..." />;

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
            Sections, Learning Modules &amp; Homework
          </h2>
          <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
            Author learning concepts, solved examples, practice MCQs, and assign homework across all 3 sections.
          </p>
        </div>
        <div className="flex gap-2">
          <Button size="sm" variant="secondary" onClick={() => setHwModal(true)}>
            <FilePlus2 className="h-4 w-4" /> Assign Homework
          </Button>
          <Button size="sm" onClick={() => setModModal(true)}>
            <Plus className="h-4 w-4" /> Create Module
          </Button>
        </div>
      </div>

      {/* Section Availability Cards */}
      <div className="grid gap-4 md:grid-cols-3">
        {sections.map((s) => (
          <Card key={s.id} className="p-5 flex items-center justify-between gap-3">
            <div>
              <Badge tone={s.is_active ? "emerald" : "rose"}>{s.is_active ? "Active Section" : "Disabled"}</Badge>
              <p className="mt-2 font-semibold text-[#111827] dark:text-white">{s.name}</p>
              <p className="text-xs font-medium text-[#4B5563] dark:text-slate-300">{s.total_modules} published module(s)</p>
            </div>
            {user?.role === "admin" && (
              <Button size="sm" variant="secondary" onClick={() => toggleSectionActive(s)}>
                {s.is_active ? "Disable" : "Enable"}
              </Button>
            )}
          </Card>
        ))}
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {modules.map((m) => (
          <Card key={m.id} className="p-5 flex items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <Badge tone="indigo">{m.section}</Badge>
                <Badge tone={m.is_published ? "emerald" : "slate"}>
                  {m.is_published ? "Published" : "Hidden"}
                </Badge>
              </div>
              <p className="mt-2 font-semibold text-[#111827] dark:text-white">{m.title}</p>
              <p className="text-xs font-medium text-[#4B5563] dark:text-slate-300">
                {m.difficulty} • {m.concepts_count} concepts • {m.examples_count} examples • {m.practice_count} MCQs
              </p>
            </div>
            <Button size="sm" variant="secondary" onClick={() => togglePublish(m)}>
              {m.is_published ? "Hide" : "Publish"}
            </Button>
          </Card>
        ))}
      </div>

      {/* Create Module Modal */}
      <Modal open={modModal} onClose={() => setModModal(false)} title="Create Learning Module">
        <form onSubmit={handleCreateModule} className="space-y-3 text-sm">
          <div className="grid gap-3 sm:grid-cols-2">
            <input
              required
              placeholder="Module Title"
              value={modForm.title}
              onChange={(e) => setModForm({ ...modForm, title: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
            <select
              value={modForm.section}
              onChange={(e) => setModForm({ ...modForm, section: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            >
              <option value="Quantitative Aptitude">Quantitative Aptitude</option>
              <option value="Logical Reasoning">Logical Reasoning</option>
              <option value="Verbal Ability">Verbal Ability</option>
            </select>
          </div>
          <textarea
            rows={2}
            required
            minLength={10}
            placeholder="Short module description"
            value={modForm.description}
            onChange={(e) => setModForm({ ...modForm, description: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white p-3 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <textarea
            rows={2}
            placeholder="Beginner-friendly introduction"
            value={modForm.introduction}
            onChange={(e) => setModForm({ ...modForm, introduction: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white p-3 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <textarea
            rows={2}
            placeholder="Core Concept Explanation (optional)"
            value={modForm.conceptExplanation}
            onChange={(e) => setModForm({ ...modForm, conceptExplanation: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white p-3 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <input
            placeholder="Key Formula / Rule / Shortcut (optional)"
            value={modForm.formulaText}
            onChange={(e) => setModForm({ ...modForm, formulaText: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <div className="grid gap-3 sm:grid-cols-2">
            <input
              placeholder="Solved Example Question (optional)"
              value={modForm.exampleQuestion}
              onChange={(e) => setModForm({ ...modForm, exampleQuestion: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
            <input
              placeholder="Solved Example Answer"
              value={modForm.exampleAnswer}
              onChange={(e) => setModForm({ ...modForm, exampleAnswer: e.target.value })}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            />
          </div>
          <Button type="submit" className="w-full">Save & Publish Module</Button>
        </form>
      </Modal>

      {/* Assign Homework Modal */}
      <Modal open={hwModal} onClose={() => setHwModal(false)} title="Assign Module Homework">
        <form onSubmit={handleCreateHomework} className="space-y-4 text-sm">
          <div>
            <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Module</label>
            <select
              value={hwForm.module_id}
              onChange={(e) => setHwForm({ ...hwForm, module_id: e.target.value })}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            >
              {modules.map((m) => (
                <option key={m.id} value={m.id}>{m.section} — {m.title}</option>
              ))}
            </select>
          </div>
          <input
            required
            placeholder="Homework Title"
            value={hwForm.title}
            onChange={(e) => setHwForm({ ...hwForm, title: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <textarea
            rows={3}
            required
            minLength={10}
            placeholder="Assignment instructions..."
            value={hwForm.instructions}
            onChange={(e) => setHwForm({ ...hwForm, instructions: e.target.value })}
            className="w-full rounded-xl border border-slate-300 bg-white p-3 text-[#111827] placeholder:text-[#6B7280] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
          />
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Deadline</label>
              <input
                type="date"
                required
                value={hwForm.due_date}
                onChange={(e) => setHwForm({ ...hwForm, due_date: e.target.value })}
                className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-[#374151] dark:text-slate-300">Max Marks</label>
              <input
                type="number"
                min={5}
                max={100}
                value={hwForm.max_marks}
                onChange={(e) => setHwForm({ ...hwForm, max_marks: e.target.value })}
                className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-[#111827] dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
              />
            </div>
          </div>
          <Button type="submit" className="w-full">Assign Homework</Button>
        </form>
      </Modal>
    </div>
  );
}
