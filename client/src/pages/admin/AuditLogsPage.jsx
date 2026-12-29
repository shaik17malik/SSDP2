import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { Badge, Card, Spinner } from "../../components/ui";
import api from "../../services/api";

export default function AuditLogsPage() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/admin/audit-logs")
      .then((res) => setLogs(res.data.data.logs || []))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner label="Loading security & administrative audit logs..." />;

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
        <h2 className="text-2xl font-bold tracking-tight text-[#111827] dark:text-white">
          Security &amp; Administrative Audit Logs
        </h2>
        <p className="mt-1 text-sm text-[#374151] dark:text-slate-300">
          Monitor authentication activity and administrative operations across SSDP.
        </p>
      </div>

      <Card className="p-6 space-y-2.5">
        {logs.length === 0 ? (
          <p className="text-sm text-[#4B5563] dark:text-slate-400">No audit events recorded yet.</p>
        ) : (
          logs.map((log) => (
            <div
              key={log.id}
              className="flex flex-col justify-between gap-2 rounded-xl border border-slate-200 bg-slate-50/80 px-4 py-3 text-xs sm:flex-row sm:items-center dark:border-slate-800 dark:bg-[#070b19]/70"
            >
              <div>
                <Badge tone="indigo">{log.action}</Badge>
                <span className="ml-2 font-semibold text-[#111827] dark:text-white">{log.actor_email}</span>
                <p className="mt-1 text-[#374151] dark:text-slate-300">{log.details}</p>
              </div>
              <span className="shrink-0 font-medium text-[#4B5563] dark:text-slate-400">
                {new Date(log.created_at).toLocaleString()}
              </span>
            </div>
          ))
        )}
      </Card>
    </div>
  );
}
