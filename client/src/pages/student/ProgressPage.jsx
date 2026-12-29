import { useEffect, useState } from "react";
import { Download, Sparkles } from "lucide-react";
import { Bar, BarChart, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { Badge, Button, Card, Spinner, StatCard } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";
import api from "../../services/api";

export default function ProgressPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/progress/me")
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  const downloadPdf = async () => {
    const res = await api.get("/progress/report.pdf", { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `SSDP_Progress_Report_${user?.usn || "student"}.pdf`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  if (loading) return <Spinner label="Compiling SSDP progress & report..." />;

  const metrics = data?.metrics || {};
  const sectionStats = metrics.section_stats || [];
  const assessmentHistory = data?.assessment_history || [];
  const hwSubs = data?.homework_submissions || [];

  return (
    <div className="space-y-6">
      <PageBreadcrumb items={[{ label: "My Progress & PDF" }]} />
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white">Progress & Official PDF Report</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Actual learning progress, practice accuracy, homework completion, and independent assessment performance.
          </p>
        </div>
        <Button onClick={downloadPdf}>
          <Download className="h-4 w-4" /> Download Official PDF Report
        </Button>
      </div>

      {data?.recommendation_text && (
        <Card className="border-violet-200 bg-violet-50/70 p-4 dark:border-indigo-500/30 dark:bg-indigo-500/10">
          <p className="flex items-center gap-2 text-xs font-medium text-violet-800 dark:text-indigo-200">
            <Sparkles className="h-4 w-4 shrink-0" /> {data.recommendation_text}
          </p>
        </Card>
      )}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Overall Learning Progress"
          value={`${metrics.overall_progress ?? 0}%`}
          subtitle={`${metrics.completed_modules ?? 0}/${metrics.total_modules ?? 0} modules`}
        />
        <StatCard
          title="Practice Accuracy"
          value={`${metrics.practice_accuracy ?? 0}%`}
          subtitle={`${metrics.practice_attempts_count ?? 0} practice quiz attempt(s)`}
          accent="cyan"
        />
        <StatCard
          title="Homework Completion"
          value={`${metrics.homework_completed ?? 0}/${metrics.homework_total ?? 0}`}
          subtitle={`Evaluated Avg: ${metrics.homework_average ?? 0}%`}
          accent="emerald"
        />
        <StatCard
          title="Assessments Score"
          value={`${metrics.assessment_score ?? 0}%`}
          subtitle={`${metrics.assessments_taken ?? 0} assessment(s) completed`}
          accent="amber"
        />
      </div>

      <Card className="p-6">
        <h3 className="text-base font-bold text-slate-900 dark:text-white">
          Section-Wise Learning vs. Practice vs. Assessments
        </h3>
        <div className="mt-4 h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={sectionStats}>
              <XAxis dataKey="section" stroke="#64748b" fontSize={12} />
              <YAxis stroke="#64748b" domain={[0, 100]} fontSize={12} />
              <Tooltip />
              <Legend />
              <Bar name="Learning Progress %" dataKey="learning_progress" fill="#7c3aed" radius={[6, 6, 0, 0]} />
              <Bar name="Practice Accuracy %" dataKey="practice_accuracy" fill="#06b6d4" radius={[6, 6, 0, 0]} />
              <Bar name="Assessment Avg %" dataKey="assessment_score" fill="#10b981" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-6 space-y-3">
          <h3 className="text-base font-bold text-slate-900 dark:text-white">Section-Wise Summary</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 uppercase text-slate-500 dark:border-slate-800 dark:text-slate-400">
                <tr>
                  <th className="py-2 pr-3">Section</th>
                  <th className="py-2 px-3">Modules</th>
                  <th className="py-2 px-3">Practice</th>
                  <th className="py-2 pl-3">Assessment</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800/70">
                {sectionStats.map((s) => (
                  <tr key={s.section}>
                    <td className="py-3 pr-3 font-medium text-slate-900 dark:text-white">{s.section}</td>
                    <td className="py-3 px-3 text-slate-600 dark:text-slate-300">
                      {s.completed_modules}/{s.total_modules} ({s.learning_progress}%)
                    </td>
                    <td className="py-3 px-3 font-medium text-violet-600 dark:text-cyan-300">{s.practice_accuracy}%</td>
                    <td className="py-3 pl-3">
                      <Badge tone="emerald">{s.assessment_score}%</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>

        <Card className="p-6 space-y-3">
          <h3 className="text-base font-bold text-slate-900 dark:text-white">Assessment History & Homework</h3>
          {assessmentHistory.length === 0 && hwSubs.length === 0 ? (
            <p className="text-xs text-slate-500 dark:text-slate-400">
              No assessment attempts or homework submissions recorded yet.
            </p>
          ) : (
            <div className="space-y-2.5">
              {assessmentHistory.slice(0, 5).map((a) => (
                <div key={a.id} className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-xs dark:border-slate-800 dark:bg-[#070b19]/70">
                  <div>
                    <p className="font-semibold text-slate-900 dark:text-white">{a.assessment_title}</p>
                    <p className="text-slate-500 dark:text-slate-400">{a.marks_obtained}/{a.total_marks} marks</p>
                  </div>
                  <Badge tone="indigo">{a.accuracy_percent}%</Badge>
                </div>
              ))}
              {hwSubs.slice(0, 5).map((h) => (
                <div key={h.id} className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-xs dark:border-slate-800 dark:bg-[#070b19]/70">
                  <div>
                    <p className="font-semibold text-slate-900 dark:text-white">{h.homework_title}</p>
                    <p className="text-slate-500 dark:text-slate-400">Homework • {h.status}</p>
                  </div>
                  <Badge tone={h.status === "evaluated" ? "emerald" : "amber"}>
                    {h.marks_awarded !== null && h.marks_awarded !== undefined ? `${h.marks_awarded} marks` : "Submitted"}
                  </Badge>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
