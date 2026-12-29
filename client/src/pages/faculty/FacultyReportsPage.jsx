import { useEffect, useState } from "react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Card, Spinner } from "../../components/ui";
import api from "../../services/api";

export default function FacultyReportsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/faculty/reports")
      .then((res) => setData(res.data.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner label="Loading cohort analytics..." />;

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-white">Cohort Readiness Distribution</h2>
      <Card className="p-6">
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data?.distribution || []}>
              <XAxis dataKey="band" stroke="#64748b" />
              <YAxis stroke="#64748b" allowDecimals={false} />
              <Tooltip contentStyle={{ backgroundColor: "#0c1326", borderColor: "#334155", color: "#fff" }} />
              <Bar dataKey="count" fill="#6366f1" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </div>
  );
}
