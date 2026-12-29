import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { ArrowLeft, UserCheck } from "lucide-react";
import { Badge, Button, Card, Spinner } from "../../components/ui";
import api, { extractErrorMessage } from "../../services/api";

export default function FacultyAssignmentsPage() {
  const [assignments, setAssignments] = useState([]);
  const [students, setStudents] = useState([]);
  const [faculty, setFaculty] = useState([]);
  const [studentId, setStudentId] = useState("");
  const [facultyId, setFacultyId] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const [aRes, sRes, fRes] = await Promise.all([
        api.get("/admin/assignments"),
        api.get("/admin/users", { params: { role: "student" } }),
        api.get("/admin/users", { params: { role: "faculty" } }),
      ]);
      setAssignments(aRes.data.data.assignments || []);
      const sts = sRes.data.data.users || [];
      const facs = fRes.data.data.users || [];
      setStudents(sts);
      setFaculty(facs);
      if (sts.length && !studentId) setStudentId(sts[0].id);
      if (facs.length && !facultyId) setFacultyId(facs[0].id);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleAssign = async (e) => {
    e.preventDefault();
    if (!studentId || !facultyId) {
      toast.error("Please select both a student and a faculty mentor.");
      return;
    }
    const duplicate = assignments.some(
      (a) => a.student_id === studentId && a.faculty_id === facultyId
    );
    if (duplicate) {
      toast.error("This student is already assigned to the selected faculty mentor.");
      return;
    }
    setSaving(true);
    try {
      await api.post("/admin/assignments", { student_id: studentId, faculty_id: facultyId });
      toast.success("Mentor assignment updated.");
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <Spinner label="Loading mentorship assignments..." />;

  return (
    <div className="space-y-6">
      <div>
        <Link
          to="/admin"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-violet-700 hover:text-violet-900 dark:text-indigo-400 dark:hover:text-indigo-300"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Admin Overview
        </Link>
      </div>

      <div>
        <h2 className="text-2xl font-bold tracking-tight text-[#111827] dark:text-white">Faculty Assignments</h2>
        <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
          Assign faculty mentors to students and manage existing mentoring relationships.
        </p>
      </div>

      <Card className="p-6">
        <form onSubmit={handleAssign} className="grid grid-cols-1 gap-4 md:grid-cols-3 md:items-end">
          <div>
            <label className="mb-1.5 block text-xs font-semibold text-[#111827] dark:text-slate-200">
              Select Student
            </label>
            <select
              value={studentId}
              onChange={(e) => setStudentId(e.target.value)}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm text-[#111827] focus:border-violet-500 focus:outline-none dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            >
              {students.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.full_name} ({s.usn || "N/A"}){s.department || s.branch ? ` • ${s.department || s.branch}` : ""}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-[#111827] dark:text-slate-200">
              Select Faculty Mentor
            </label>
            <select
              value={facultyId}
              onChange={(e) => setFacultyId(e.target.value)}
              className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm text-[#111827] focus:border-violet-500 focus:outline-none dark:border-slate-700 dark:bg-[#070b19] dark:text-white"
            >
              {faculty.map((f) => (
                <option key={f.id} value={f.id}>
                  {f.full_name}{f.department ? ` • ${f.department}` : ""}
                </option>
              ))}
            </select>
          </div>

          <Button type="submit" loading={saving} className="w-full md:w-auto">
            <UserCheck className="h-4 w-4" /> Assign Mentor
          </Button>
        </form>
      </Card>

      <Card className="overflow-x-auto p-6 space-y-4">
        <h3 className="text-base font-bold text-[#111827] dark:text-white">Existing Mentorship Assignments</h3>
        {assignments.length === 0 ? (
          <p className="text-sm text-[#4B5563] dark:text-slate-400">No student-mentor assignments found yet.</p>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 text-xs font-bold uppercase tracking-wider text-[#374151] dark:border-slate-800 dark:text-slate-300">
              <tr>
                <th className="py-2.5 pr-4">Student Name</th>
                <th className="py-2.5 px-4">Student USN</th>
                <th className="py-2.5 px-4">Assigned Faculty Mentor</th>
                <th className="py-2.5 pl-4 text-right">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800/70">
              {assignments.map((a) => (
                <tr key={a.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-900/40">
                  <td className="py-3 pr-4 font-semibold text-[#111827] dark:text-white">{a.student_name}</td>
                  <td className="py-3 px-4 text-xs font-medium text-[#4B5563] dark:text-slate-300">{a.student_usn || "—"}</td>
                  <td className="py-3 px-4 text-sm font-medium text-[#111827] dark:text-slate-200">{a.faculty_name}</td>
                  <td className="py-3 pl-4 text-right">
                    <Badge tone="emerald">Active</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}
