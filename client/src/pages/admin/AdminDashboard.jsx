import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, BarChart3, BookOpen, ClipboardCheck, ShieldAlert, UserCheck, Users } from "lucide-react";
import { Card, Spinner, StatCard } from "../../components/ui";
import api from "../../services/api";

export default function AdminDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/admin/analytics")
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner label="Loading SSDP platform overview..." />;

  const users = data?.users || {};
  const eng = data?.engagement || {};

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold tracking-tight text-[#111827] dark:text-white">Admin Overview</h2>
        <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
          Manage learning sections, question banks, users, faculty activities, and platform information.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total Accounts"
          value={users.total ?? 0}
          subtitle={`${users.students ?? 0} students • ${users.faculty ?? 0} faculty • ${users.admins ?? 1} admin`}
          icon={Users}
          accent="indigo"
        />
        <StatCard
          title="Learning Modules"
          value={eng.modules_count ?? 0}
          subtitle="Quantitative, Logical, Verbal"
          icon={BookOpen}
          accent="emerald"
        />
        <StatCard
          title="Assessments Taken"
          value={eng.assessments_taken ?? 0}
          subtitle={`${eng.practice_attempts ?? 0} practice runs`}
          icon={ClipboardCheck}
          accent="cyan"
        />
        <StatCard
          title="Homework & Faculty"
          value={eng.homework_submitted ?? 0}
          subtitle={`${eng.faculty_actions ?? 0} faculty authored items`}
          icon={BarChart3}
          accent="amber"
        />
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Link to="/admin/users" className="group block">
          <Card className="h-full p-6 transition hover:border-violet-400 hover:shadow-md dark:hover:border-indigo-500/60">
            <div className="flex items-center justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-100 text-violet-700 dark:bg-indigo-500/15 dark:text-indigo-300">
                <Users className="h-5 w-5" />
              </div>
              <ArrowRight className="h-4 w-4 text-[#4B5563] transition group-hover:translate-x-0.5 group-hover:text-violet-700 dark:text-slate-400" />
            </div>
            <h3 className="mt-4 text-base font-semibold text-[#111827] dark:text-white">User Directory</h3>
            <p className="mt-1.5 text-sm leading-relaxed text-[#374151] dark:text-slate-300">
              Provision faculty accounts and manage student/faculty account access.
            </p>
          </Card>
        </Link>

        <Link to="/admin/assignments" className="group block">
          <Card className="h-full p-6 transition hover:border-violet-400 hover:shadow-md dark:hover:border-indigo-500/60">
            <div className="flex items-center justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300">
                <UserCheck className="h-5 w-5" />
              </div>
              <ArrowRight className="h-4 w-4 text-[#4B5563] transition group-hover:translate-x-0.5 group-hover:text-violet-700 dark:text-slate-400" />
            </div>
            <h3 className="mt-4 text-base font-semibold text-[#111827] dark:text-white">Faculty Assignments</h3>
            <p className="mt-1.5 text-sm leading-relaxed text-[#374151] dark:text-slate-300">
              Assign students to faculty mentors for academic and skill development support.
            </p>
          </Card>
        </Link>

        <Link to="/admin/audit-logs" className="group block">
          <Card className="h-full p-6 transition hover:border-violet-400 hover:shadow-md dark:hover:border-indigo-500/60">
            <div className="flex items-center justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-amber-100 text-amber-700 dark:bg-amber-500/15 dark:text-amber-300">
                <ShieldAlert className="h-5 w-5" />
              </div>
              <ArrowRight className="h-4 w-4 text-[#4B5563] transition group-hover:translate-x-0.5 group-hover:text-violet-700 dark:text-slate-400" />
            </div>
            <h3 className="mt-4 text-base font-semibold text-[#111827] dark:text-white">Security Audit Logs</h3>
            <p className="mt-1.5 text-sm leading-relaxed text-[#374151] dark:text-slate-300">
              Monitor authentication activity and administrative operations.
            </p>
          </Card>
        </Link>
      </div>
    </div>
  );
}
