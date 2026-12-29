import { useEffect, useState } from "react";
import toast from "react-hot-toast";
import { ClipboardCheck } from "lucide-react";
import { Badge, Button, Card, EmptyState, Modal, Spinner } from "../../components/ui";
import api, { extractErrorMessage } from "../../services/api";

export default function SubmissionsReviewPage() {
  const [submissions, setSubmissions] = useState([]);
  const [active, setActive] = useState(null);
  const [marks, setMarks] = useState(15);
  const [feedback, setFeedback] = useState("");
  const [status, setStatus] = useState("evaluated");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const loadQueue = async () => {
    setLoading(true);
    try {
      const res = await api.get("/homework/submissions/queue");
      setSubmissions(res.data.data.submissions || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadQueue();
  }, []);

  const openEvaluate = (sub) => {
    setActive(sub);
    setMarks(sub.marks_awarded ?? sub.auto_score ?? 15);
    setFeedback(sub.feedback || "");
    setStatus("evaluated");
  };

  const handleEvaluate = async (e) => {
    e.preventDefault();
    if (!active) return;
    setSaving(true);
    try {
      await api.patch(`/homework/submissions/${active.id}/evaluate`, {
        marks_awarded: Number(marks),
        feedback,
        status,
      });
      toast.success("Homework evaluated and student notified.");
      setActive(null);
      loadQueue();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <Spinner label="Loading homework evaluation queue..." />;

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-white">Student Homework Evaluation Queue</h2>
      {submissions.length === 0 ? (
        <EmptyState
          icon={ClipboardCheck}
          title="No homework submissions yet"
          description="Student homework submissions will appear here for evaluation."
        />
      ) : (
        <div className="space-y-3">
          {submissions.map((s) => (
            <Card key={s.id} className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center">
              <div>
                <div className="flex items-center gap-2">
                  <Badge tone={s.status === "evaluated" ? "emerald" : "amber"}>{s.status}</Badge>
                  <span className="text-xs text-slate-400">
                    {s.student_name} ({s.student_usn})
                  </span>
                </div>
                <h3 className="mt-1.5 text-base font-semibold text-white">{s.homework_title}</h3>
                <p className="mt-1 line-clamp-2 text-xs text-slate-400">
                  {s.written_response || `Auto-evaluated objective score: ${s.auto_score}/${s.objective_max}`}
                </p>
              </div>
              <Button size="sm" onClick={() => openEvaluate(s)}>
                {s.status === "evaluated" ? `Evaluated (${s.marks_awarded}/${s.max_marks})` : "Evaluate Submission"}
              </Button>
            </Card>
          ))}
        </div>
      )}

      <Modal open={Boolean(active)} onClose={() => setActive(null)} title={`Evaluate: ${active?.homework_title || ""}`}>
        {active && (
          <form onSubmit={handleEvaluate} className="space-y-4">
            <div className="rounded-xl border border-slate-800 bg-[#070b19] p-4 text-sm text-slate-300 space-y-2">
              <p className="text-xs font-semibold text-indigo-300">
                {active.student_name} ({active.student_usn})
              </p>
              {active.written_response && <p className="whitespace-pre-line">{active.written_response}</p>}
              {active.objective_max > 0 && (
                <p className="text-xs text-cyan-300">
                  Objective auto-score: {active.auto_score} / {active.objective_max}
                </p>
              )}
              {active.attachment?.url && (
                <a href={active.attachment.url} target="_blank" rel="noreferrer" className="text-xs text-indigo-400 underline">
                  View Attachment ({active.attachment.original_name})
                </a>
              )}
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs text-slate-300">Marks Awarded (Max {active.max_marks})</label>
                <input
                  type="number"
                  min={0}
                  max={active.max_marks}
                  step="0.5"
                  value={marks}
                  onChange={(e) => setMarks(e.target.value)}
                  className="w-full rounded-xl border border-slate-700 bg-[#070b19] px-3 py-2 text-sm text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs text-slate-300">Status</label>
                <select
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                  className="w-full rounded-xl border border-slate-700 bg-[#070b19] px-3 py-2 text-sm text-white"
                >
                  <option value="evaluated">Evaluated & Graded</option>
                  <option value="revision_required">Revision Required</option>
                </select>
              </div>
            </div>

            <div>
              <label className="mb-1 block text-xs text-slate-300">Faculty Feedback</label>
              <textarea
                rows={4}
                required
                minLength={3}
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-[#070b19] p-3 text-sm text-white"
              />
            </div>

            <Button type="submit" loading={saving} className="w-full">Save Homework Grade</Button>
          </form>
        )}
      </Modal>
    </div>
  );
}
