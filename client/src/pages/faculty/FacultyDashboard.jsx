import { useEffect, useState } from "react";
import { BookOpen, CheckCircle2, Clock, Database, Users } from "lucide-react";
import { Spinner, StatCard } from "../../components/ui";
import api from "../../services/api";

export default function FacultyDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/faculty/dashboard")
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner label="Loading SSDP faculty portal..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">SSDP Faculty Overview</h2>
        <p className="text-sm text-slate-400">
          Author modules, solved examples, practice MCQs, homework assignments, and assessment question banks.
        </p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard title="Assigned Mentees" value={data?.assigned_students_count ?? 0} icon={Users} accent="indigo" />
        <StatCard title="Pending Homework" value={data?.pending_reviews_count ?? 0} icon={Clock} accent="amber" />
        <StatCard title="Published Modules" value={data?.published_modules_count ?? 0} icon={BookOpen} accent="emerald" />
        <StatCard title="Question Bank Size" value={data?.question_bank_total ?? 0} subtitle={`Avg Readiness: ${data?.average_cohort_readiness ?? 0}%`} icon={Database} accent="cyan" />
      </div>
    </div>
  );
}
