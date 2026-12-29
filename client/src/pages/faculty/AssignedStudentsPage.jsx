import { useEffect, useState } from "react";
import { Download, Eye } from "lucide-react";
import { Badge, Button, Card, Modal, Spinner } from "../../components/ui";
import api from "../../services/api";

export default function AssignedStudentsPage() {
  const [students, setStudents] = useState([]);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/faculty/students")
      .then((res) => setStudents(res.data.data.students || []))
      .finally(() => setLoading(false));
  }, []);

  const openStudent = async (id) => {
    const res = await api.get(`/faculty/students/${id}`);
    setDetail(res.data.data);
  };

  const downloadPdf = async (student) => {
    const res = await api.get(`/progress/reports/${student.id}/pdf`, { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `SSDP_Report_${student.usn || student.id}.pdf`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  if (loading) return <Spinner label="Loading student cohort..." />;

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-white">Student Cohort Performance</h2>
      <Card className="p-6 overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
            <tr>
              <th className="py-2.5 pr-4">Student</th>
              <th className="py-2.5 px-4">USN</th>
              <th className="py-2.5 px-4">Readiness</th>
              <th className="py-2.5 px-4">Assessments</th>
              <th className="py-2.5 px-4">Modules</th>
              <th className="py-2.5 pl-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {students.map((st) => (
              <tr key={st.id}>
                <td className="py-3 pr-4">
                  <p className="font-semibold text-white">{st.full_name}</p>
                  <p className="text-xs text-slate-400">{st.branch} • Sem {st.semester}</p>
                </td>
                <td className="py-3 px-4 font-mono text-xs text-slate-300">{st.usn}</td>
                <td className="py-3 px-4"><Badge tone="indigo">{st.overall_readiness}%</Badge></td>
                <td className="py-3 px-4 text-slate-300">{st.assessment_score}%</td>
                <td className="py-3 px-4 text-slate-300">{st.module_progress}%</td>
                <td className="py-3 pl-4 text-right space-x-2">
                  <Button size="sm" variant="secondary" onClick={() => openStudent(st.id)}>
                    <Eye className="h-3.5 w-3.5" /> Record
                  </Button>
                  <Button size="sm" onClick={() => downloadPdf(st)}>
                    <Download className="h-3.5 w-3.5" /> PDF
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Modal open={Boolean(detail)} onClose={() => setDetail(null)} title={detail?.student?.full_name || "Student Record"}>
        {detail && (
          <div className="space-y-4 text-sm">
            <div className="grid grid-cols-2 gap-3 rounded-xl border border-slate-800 bg-[#070b19] p-4">
              <div><span className="text-xs text-slate-400">Overall Readiness:</span> <p className="font-bold text-indigo-400">{detail.metrics.overall_readiness}%</p></div>
              <div><span className="text-xs text-slate-400">Assessments Taken:</span> <p className="font-bold text-white">{detail.assessments.length}</p></div>
            </div>
            <div>
              <h4 className="font-semibold text-white mb-2">Homework Submissions ({detail.homework_submissions?.length || 0})</h4>
              {(detail.homework_submissions || []).map((s) => (
                <div key={s.id} className="rounded-xl border border-slate-800 p-3 mb-2 text-xs">
                  <div className="flex justify-between">
                    <span className="font-semibold text-white">{s.homework_title}</span>
                    <Badge>{s.status}</Badge>
                  </div>
                  <p className="mt-1 text-slate-400">{s.written_response || `Objective Score: ${s.auto_score}`}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
